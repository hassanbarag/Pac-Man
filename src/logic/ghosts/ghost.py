import random
from enum import Enum, auto

from src.logic.core.types import Cell, Direction, Maze
from src.default_values import CHASE_SPEED, EDIBLE_SPEED
from src.logic.player import can_move
from src.ui.protocols import GhostView

UNREACHABLE = 10**9  # distance of a cell that cannot be reached


class GhostMode(Enum):
    """What a ghost is doing."""

    CHASE = auto()   # hunting the player
    EDIBLE = auto()  # scared: runs away and can be eaten
    EATEN = auto()   # waiting in its corner to come back


def _opposite(direction: Direction) -> Direction:
    """Return the direction that points the other way."""
    return Direction((-direction.dx, -direction.dy))


class Ghost:
    """A ghost that moves through the maze on its own.

    It decides on each cell and turns back only if scared or in a dead end.
    """

    def __init__(self, index: int, start: Cell, maze: Maze,
                 edible_duration: float, respawn_delay: float,
                 rng: random.Random | None = None) -> None:
        """Place the ghost on its start cell.

        Args:
            index: Ghost number (0-3); the UI picks its colour from it.
            start: Start and respawn cell (a corner of the maze).
            maze: Wall bitmask grid (not copied, not modified).
            edible_duration: Seconds a ghost stays edible.
            respawn_delay: Seconds an eaten ghost waits in its corner.
            rng: Random source for ties; a fresh one if not given.

        Raises:
            ValueError: A duration is not positive or *start* is outside
                the maze.
        """
        if edible_duration <= 0 or respawn_delay <= 0:
            raise ValueError("durations must be positive")
        x, y = start
        if not (0 <= y < len(maze) and 0 <= x < len(maze[y])):
            raise ValueError(f"start cell {start} is outside the maze")
        self._index = index
        self._start = start
        self._maze = maze
        self._edible_duration = edible_duration
        self._respawn_delay = respawn_delay
        self._rng = rng if rng is not None else random.Random()
        self._mode = GhostMode.CHASE
        self._timer = 0.0
        self._cell: Cell = start
        self._offset = 0.0
        self._moving: Direction | None = None

    @property
    def index(self) -> int:
        """Ghost number (0-3)."""
        return self._index

    @property
    def mode(self) -> GhostMode:
        """What the ghost is doing now."""
        return self._mode

    @property
    def cell(self) -> Cell:
        """The cell the ghost is on, or is leaving."""
        return self._cell

    @property
    def position(self) -> tuple[float, float]:
        """Position in cell coordinates (integers when on a cell)."""
        x, y = self._cell
        if self._moving is None:
            return float(x), float(y)
        return (x + self._moving.dx * self._offset,
                y + self._moving.dy * self._offset)

    @property
    def speed(self) -> float:
        """Cells per second in the current mode."""
        return EDIBLE_SPEED if self._mode is GhostMode.EDIBLE \
            else CHASE_SPEED

    def view(self) -> GhostView:
        """Return what the UI needs to draw this ghost."""
        x, y = self.position
        return GhostView(x, y, self._index,
                         edible=self._mode is GhostMode.EDIBLE,
                         eaten=self._mode is GhostMode.EATEN)

    def make_edible(self) -> None:
        """Scare the ghost (a super-pacgum was eaten); eaten ghosts wait."""
        if self._mode is GhostMode.EATEN:
            return
        self._mode = GhostMode.EDIBLE
        self._timer = self._edible_duration
        self._reverse()

    def eat(self) -> None:
        """Send the ghost home to wait (the player ate it)."""
        self._mode = GhostMode.EATEN
        self._timer = self._respawn_delay
        self.reset_position()

    def reset(self) -> None:
        """Return to the start cell, hunting again."""
        self._mode = GhostMode.CHASE
        self._timer = 0.0
        self.reset_position()

    def reset_position(self) -> None:
        """Stand still on the start cell."""
        self._cell = self._start
        self._offset = 0.0
        self._moving = None

    def update(self, dt: float, from_player: dict[Cell, int]) -> None:
        """Advance the ghost by *dt* seconds.

        Args:
            dt: Seconds since the last update.
            from_player: Steps from the player's cell to every cell (see
                ``distance_map``). Chasing goes down this number, fleeing
                goes up.
        """
        if self._mode is GhostMode.EATEN:
            self._timer -= dt
            if self._timer <= 0:
                self._mode = GhostMode.CHASE
            return
        if self._mode is GhostMode.EDIBLE:
            self._timer -= dt
            if self._timer <= 0:
                self._mode = GhostMode.CHASE
        self._move(dt, from_player)

    def _move(self, dt: float, from_player: dict[Cell, int]) -> None:
        """Walk for *dt* seconds, one cell at a time."""
        distance = self.speed * dt
        while distance > 0:
            if self._offset == 0.0 and not self._choose(from_player):
                return
            assert self._moving is not None
            step = min(distance, 1.0 - self._offset)
            self._offset += step
            distance -= step
            if self._offset >= 1.0:
                self._cell = (self._cell[0] + self._moving.dx,
                              self._cell[1] + self._moving.dy)
                self._offset = 0.0

    def _choose(self, from_player: dict[Cell, int]) -> bool:
        """Pick where to go next from a cell; return False if boxed in."""
        options = [d for d in Direction
                   if can_move(self._maze, self._cell, d)]
        if not options:
            self._moving = None
            return False
        if self._moving is not None and len(options) > 1:
            back = _opposite(self._moving)
            options = [d for d in options if d is not back]
        scores = {d: from_player.get(
            (self._cell[0] + d.dx, self._cell[1] + d.dy), UNREACHABLE)
            for d in options}
        flee = self._mode is GhostMode.EDIBLE
        best = max(scores.values()) if flee else min(scores.values())
        self._moving = self._rng.choice(
            [d for d in options if scores[d] == best])
        return True

    def _reverse(self) -> None:
        """Turn around at once if between two cells."""
        if self._moving is None or self._offset == 0.0:
            return
        self._cell = (self._cell[0] + self._moving.dx,
                      self._cell[1] + self._moving.dy)
        self._offset = 1.0 - self._offset
        self._moving = _opposite(self._moving)
