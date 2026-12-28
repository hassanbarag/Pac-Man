import random
from dataclasses import dataclass

from src.logic.core.types import WALL_ALL, Cell
from src.default_values import RANDOM_SEED
from src.logic.level.errors import LevelError
from src.logic.maze import MazeLayout


@dataclass(frozen=True)
class Level:
    """What a level contains when it starts.

    It never changes: the game keeps its own copy of the pacgum sets.

    Attributes:
        maze: The maze of the level.
        player_start: Cell where the player starts and respawns.
        ghost_starts: Start and respawn cell of each ghost (index 0-3).
        pacgums: Cells holding a small pacgum.
        super_pacgums: Cells holding a super-pacgum (the four corners).
        max_time: Seconds allowed to finish the level.
    """

    maze: MazeLayout
    player_start: Cell
    ghost_starts: tuple[Cell, Cell, Cell, Cell]
    pacgums: frozenset[Cell]
    super_pacgums: frozenset[Cell]
    max_time: int


def scatter_pacgums(free_cells: list[Cell], count: int,
                    seed: int) -> frozenset[Cell]:
    """Pick *count* cells of *free_cells* at random.

    A fixed seed always gives the same cells; seed 0 gives new ones.

    Args:
        free_cells: Candidate cells.
        count: How many pacgums to place; at least 1.
        seed: The maze seed (0 means random).

    Returns:
        The chosen cells (all of them if *count* is not smaller).
    """
    if count >= len(free_cells):
        return frozenset(free_cells)
    rng = random.Random(seed if seed != RANDOM_SEED else None)
    return frozenset(rng.sample(free_cells, count))


def build_level(maze: MazeLayout, max_time: int, pacgum: int) -> Level:
    """Place the player, the ghosts and the pacgums in *maze*.

    Player at the centre; ghosts and super-pacgums in the corners.

    Args:
        maze: A maze from ``generate_maze``.
        max_time: Seconds allowed to finish the level.
        pacgum: Small pacgums to place at random; at least 1.

    Returns:
        The level, ready to play.

    Raises:
        LevelError: *pacgum* is below 1, or the maze leaves no cell for a
            pacgum.
    """
    if pacgum < 1:
        raise LevelError(f"pacgum must be at least 1, got {pacgum}")
    reserved = {maze.center, *maze.corners}
    free_cells: list[Cell] = [
        (x, y)
        for y, row in enumerate(maze.cells)
        for x, value in enumerate(row)
        if value != WALL_ALL and (x, y) not in reserved
    ]
    if not free_cells:
        raise LevelError("the maze has no room for pacgums")
    pacgums = scatter_pacgums(free_cells, pacgum, maze.seed)
    return Level(
        maze=maze,
        player_start=maze.center,
        ghost_starts=maze.corners,
        pacgums=pacgums,
        super_pacgums=frozenset(maze.corners),
        max_time=max_time,
    )
