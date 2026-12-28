import contextlib
import io
from typing import Any

from src.logic.core.types import WALL_ALL, Cell, Maze
from src.default_values import PERFECT_MAZE, RANDOM_SEED

from .errors import MazeError
from .layout import MazeLayout


def _load_package() -> Any:
    """Import the assigned package, or explain how to install it."""
    try:
        from mazegenerator import MazeGenerator
    except ImportError as error:
        raise MazeError(
            "the maze generator package is not installed "
            "(run 'make install')") from error
    return MazeGenerator


def _copy_grid(raw: Any, width: int, height: int) -> Maze:
    """Return a private copy of the package grid, after checking it."""
    if (not isinstance(raw, list) or len(raw) != height
            or any(not isinstance(row, list) or len(row) != width
                   for row in raw)):
        raise MazeError(f"the generator did not return a {width}x{height} "
                        "grid")
    cells: Maze = []
    for row in raw:
        if any(type(value) is not int or not 0 <= value <= WALL_ALL
               for value in row):
            raise MazeError("the generator returned an invalid wall value")
        cells.append(list(row))
    return cells


def _nearest_open_cell(cells: Maze, target: Cell) -> Cell:
    """Return the open cell closest to *target* (ties: top-left first)."""
    target_x, target_y = target
    candidates = [
        (abs(x - target_x) + abs(y - target_y), y, x)
        for y, row in enumerate(cells)
        for x, value in enumerate(row)
        if value != WALL_ALL
    ]
    if not candidates:
        raise MazeError("the maze has no open cell")
    _, y, x = min(candidates)
    return x, y


def generate_maze(width: int, height: int,
                  seed: int = RANDOM_SEED) -> MazeLayout:
    """Generate a Pac-Man compatible maze with the assigned package.

    The size and seed are validated by the parser, not here.

    Args:
        width: Number of columns.
        height: Number of rows.
        seed: Fixed seed for a repeatable maze; 0 for a random one.

    Returns:
        The maze with its start cell and corners.

    Raises:
        MazeError: Package missing or failing, or an unusable result.
            Nothing else is raised.
    """
    package_class = _load_package()
    try:
        # the assigned package prints notices; keep the terminal clean
        with contextlib.redirect_stdout(io.StringIO()):
            generator = package_class(size=(width, height),
                                      perfect=PERFECT_MAZE, seed=seed)
            raw_cells = generator.maze
            has_path = generator.shortest_path is not False
    except Exception as error:  # third-party code: anything can fail
        raise MazeError(
            f"the maze generator failed ({type(error).__name__}: {error})"
        ) from error
    if not has_path:
        raise MazeError("the generated maze is not fully connected")

    cells = _copy_grid(raw_cells, width, height)
    corners = ((0, 0), (width - 1, 0), (0, height - 1),
               (width - 1, height - 1))
    if any(cells[y][x] == WALL_ALL for x, y in corners):
        raise MazeError("a maze corner is blocked")
    return MazeLayout(
        cells=cells,
        seed=seed,
        center=_nearest_open_cell(cells, (width // 2, height // 2)),
        corners=corners,
    )
