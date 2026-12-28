from src.logic.core.types import WALL_ALL, Cell, Direction, Maze
from src.default_values import PLAYER_SPEED

_OPPOSITE: dict[Direction, Direction] = {
    Direction.UP: Direction.DOWN,
    Direction.DOWN: Direction.UP,
    Direction.LEFT: Direction.RIGHT,
    Direction.RIGHT: Direction.LEFT,
}


def can_move(maze: Maze, cell: Cell, direction: Direction) -> bool:
    """Tell whether one step from *cell* in *direction* is free.

    Args:
        maze: Wall bitmask grid, ``maze[y][x]``.
        cell: The ``(x, y)`` cell the step starts from.
        direction: The direction of the step.

    Returns:
        False if a wall, a closed ("42") cell or the maze edge is in the
        way, True otherwise.
    """
    x, y = cell
    nx, ny = x + direction.dx, y + direction.dy
    if not (0 <= ny < len(maze) and 0 <= nx < len(maze[ny])):
        return False
    if maze[y][x] & direction.wall_bit:
        return False
    return maze[ny][nx] & WALL_ALL != WALL_ALL


class Player:
    """Pac-Man: moves through the maze following the requested direction.

    It goes on until a wall and remembers a turn until it is possible.
    """

    def __init__(self, start: Cell, maze: Maze,
                 speed: float = PLAYER_SPEED) -> None:
        """Place the player on *start*, standing still.

        Args:
            start: Cell where the player starts.
            maze: Wall bitmask grid (not copied, not modified).
            speed: Cells per second; must be positive.

        Raises:
            ValueError: *speed* is not positive or *start* is outside
                the maze.
        """
        if speed <= 0:
            raise ValueError(f"speed must be positive, got {speed}")
        x, y = start
        if not (0 <= y < len(maze) and 0 <= x < len(maze[y])):
            raise ValueError(f"start cell {start} is outside the maze")
        self._maze = maze
        self._speed = speed
        self._cell: Cell = start
        self._offset = 0.0   # progress from _cell towards the next cell
        self._moving: Direction | None = None
        self._wanted: Direction | None = None

    @property
    def position(self) -> tuple[float, float]:
        """Position in cell coordinates (integers when on a cell)."""
        x, y = self._cell
        if self._moving is None:
            return float(x), float(y)
        return (x + self._moving.dx * self._offset,
                y + self._moving.dy * self._offset)

    @property
    def cell(self) -> Cell:
        """The cell the player is on, or is leaving."""
        return self._cell

    @property
    def direction(self) -> Direction | None:
        """The direction of travel, or None when standing still."""
        return self._moving

    @property
    def speed(self) -> float:
        """Cells per second."""
        return self._speed

    @speed.setter
    def speed(self, value: float) -> None:
        """Change the speed (e.g. the speed-boost cheat)."""
        if value <= 0:
            raise ValueError(f"speed must be positive, got {value}")
        self._speed = value

    def set_direction(self, direction: Direction) -> None:
        """Ask to head in *direction* as soon as the maze allows it."""
        self._wanted = direction

    def reset(self, start: Cell) -> None:
        """Stand still on *start* and forget any requested direction."""
        self._cell = start
        self._offset = 0.0
        self._moving = None
        self._wanted = None

    def update(self, dt: float) -> None:
        """Advance the player by *dt* seconds.

        It moves one cell at a time, so a long *dt* never skips a wall.
        """
        distance = self._speed * dt
        while distance > 0:
            self._reverse_if_asked()
            if self._offset == 0.0 and not self._choose_direction():
                return
            assert self._moving is not None
            step = min(distance, 1.0 - self._offset)
            self._offset += step
            distance -= step
            if self._offset >= 1.0:
                self._cell = (self._cell[0] + self._moving.dx,
                              self._cell[1] + self._moving.dy)
                self._offset = 0.0

    def _reverse_if_asked(self) -> None:
        """Turn around at once if asked while between two cells."""
        if (self._moving is None or self._offset == 0.0
                or self._wanted is not _OPPOSITE[self._moving]):
            return
        self._cell = (self._cell[0] + self._moving.dx,
                      self._cell[1] + self._moving.dy)
        self._offset = 1.0 - self._offset
        self._moving = self._wanted
        self._wanted = None

    def _choose_direction(self) -> bool:
        """Pick the direction to follow; return False if blocked."""
        wanted = self._wanted
        if wanted is not None and can_move(self._maze, self._cell, wanted):
            self._moving = wanted
            self._wanted = None
        elif (self._moving is not None
              and not can_move(self._maze, self._cell, self._moving)):
            self._moving = None
        return self._moving is not None
