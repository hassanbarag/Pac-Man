from enum import Enum

# Maze encoding (bit set = wall)
WALL_N: int = 1
WALL_E: int = 2
WALL_S: int = 4
WALL_W: int = 8
WALL_ALL: int = 15

Maze = list[list[int]]
Cell = tuple[int, int]


class Direction(Enum):
    """The four movement directions; value is ``(dx, dy)``."""

    UP = (0, -1)
    RIGHT = (1, 0)
    DOWN = (0, 1)
    LEFT = (-1, 0)

    @property
    def dx(self) -> int:
        """Horizontal step (-1, 0 or 1)."""
        return self.value[0]

    @property
    def dy(self) -> int:
        """Vertical step (-1, 0 or 1)."""
        return self.value[1]

    @property
    def wall_bit(self) -> int:
        """The maze bit that blocks leaving a cell in this direction."""
        return {
            Direction.UP: WALL_N,
            Direction.RIGHT: WALL_E,
            Direction.DOWN: WALL_S,
            Direction.LEFT: WALL_W,
        }[self]
