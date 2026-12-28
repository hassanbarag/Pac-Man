from dataclasses import dataclass

from src.logic.core.types import Cell, Maze


@dataclass(frozen=True)
class MazeLayout:
    """A generated maze.

    Attributes:
        cells: Wall bitmask grid, ``cells[y][x]`` (bit set = wall).
        seed: Seed used; 0 means the maze was random.
        center: Open cell nearest to the geometric centre (player start).
        corners: Top-left, top-right, bottom-left, bottom-right cells.
    """

    cells: Maze
    seed: int
    center: Cell
    corners: tuple[Cell, Cell, Cell, Cell]

    @property
    def width(self) -> int:
        """Number of columns."""
        return len(self.cells[0])

    @property
    def height(self) -> int:
        """Number of rows."""
        return len(self.cells)
