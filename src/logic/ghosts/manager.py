import math
import random
from collections.abc import Sequence
from dataclasses import dataclass

from src.logic.core.types import Cell, Maze
from src.default_values import COLLISION_DISTANCE
from src.logic.ghosts.ghost import Ghost, GhostMode
from src.logic.ghosts.pathing import distance_map
from src.ui.protocols import GhostView


@dataclass(frozen=True)
class CollisionResult:
    """What happened when the player met the ghosts.

    Attributes:
        eaten: Number of edible ghosts the player ate.
        player_hit: True if a ghost that is not edible touched the player.
    """

    eaten: int = 0
    player_hit: bool = False


class Ghosts:
    """All the ghosts of a level: movement, scare and collisions."""

    def __init__(self, starts: Sequence[Cell], maze: Maze,
                 edible_duration: float, respawn_delay: float,
                 rng: random.Random | None = None) -> None:
        """Create one ghost on each start cell.

        Args:
            starts: Start cell of each ghost, in order (the corners).
            maze: Wall bitmask grid (not copied, not modified).
            edible_duration: Seconds ghosts stay edible.
            respawn_delay: Seconds an eaten ghost waits in its corner.
            rng: Random source shared by the ghosts (for tests).

        Raises:
            ValueError: No start cell is given, or a ghost is invalid.
        """
        if not starts:
            raise ValueError("at least one ghost is needed")
        rng = rng if rng is not None else random.Random()
        self._maze = maze
        self._ghosts = [Ghost(i, cell, maze, edible_duration,
                              respawn_delay, rng)
                        for i, cell in enumerate(starts)]
        self._distances: dict[Cell, int] = {}
        self._distances_from: Cell | None = None
        self.frozen = False   # cheat: ghosts stand still

    @property
    def ghosts(self) -> list[Ghost]:
        """The ghosts, in order."""
        return list(self._ghosts)

    def views(self) -> list[GhostView]:
        """Return what the UI needs to draw every ghost."""
        return [ghost.view() for ghost in self._ghosts]

    def update(self, dt: float, player_cell: Cell) -> None:
        """Move every ghost for *dt* seconds (nothing if frozen).

        Args:
            dt: Seconds since the last update.
            player_cell: The cell the player is on.
        """
        if self.frozen:
            return
        if player_cell != self._distances_from:
            self._distances = distance_map(self._maze, player_cell)
            self._distances_from = player_cell
        for ghost in self._ghosts:
            ghost.update(dt, self._distances)

    def frighten(self) -> None:
        """Make every ghost edible (a super-pacgum was eaten)."""
        for ghost in self._ghosts:
            ghost.make_edible()

    def collide(self, player_pos: tuple[float, float]) -> CollisionResult:
        """Check the ghosts against the player.

        Edible ghosts are eaten, eaten ones ignored; any other is a hit.

        Args:
            player_pos: Player position in cell coordinates.

        Returns:
            How many ghosts were eaten and whether the player was hit.
        """
        eaten = 0
        hit = False
        for ghost in self._ghosts:
            if ghost.mode is GhostMode.EATEN:
                continue
            gx, gy = ghost.position
            if math.hypot(gx - player_pos[0],
                          gy - player_pos[1]) >= COLLISION_DISTANCE:
                continue
            if ghost.mode is GhostMode.EDIBLE:
                ghost.eat()
                eaten += 1
            else:
                hit = True
        return CollisionResult(eaten=eaten, player_hit=hit)

    def reset(self) -> None:
        """Send every ghost back to its corner (after a life is lost)."""
        for ghost in self._ghosts:
            ghost.reset()
