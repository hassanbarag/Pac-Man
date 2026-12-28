from collections import deque

from src.logic.player import can_move
from src.logic.core.types import Cell, Direction, Maze


def distance_map(maze: Maze, source: Cell) -> dict[Cell, int]:
    """Count the steps from *source* to every cell that can be reached.

    Args:
        maze: Wall bitmask grid, ``maze[y][x]``.
        source: The ``(x, y)`` cell the count starts from.

    Returns:
        A dict ``cell -> steps``. Cells cut off by walls are missing.

    Raises:
        ValueError: *source* is outside the maze.
    """
    x, y = source
    if not (0 <= y < len(maze) and 0 <= x < len(maze[y])):
        raise ValueError(f"cell {source} is outside the maze")
    distances: dict[Cell, int] = {source: 0}
    queue: deque[Cell] = deque([source])
    while queue:
        cell = queue.popleft()
        for direction in Direction:
            if not can_move(maze, cell, direction):
                continue
            neighbour = (cell[0] + direction.dx, cell[1] + direction.dy)
            if neighbour not in distances:
                distances[neighbour] = distances[cell] + 1
                queue.append(neighbour)
    return distances
