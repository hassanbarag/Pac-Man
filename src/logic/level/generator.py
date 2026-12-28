from src.logic.level.errors import LevelError
from src.logic.level.model import Level, build_level
from src.logic.maze import MazeError, generate_maze
from src.parser import LevelSpec


class LevelGenerator:
    """Builds each level of a game when it is asked for.

    Each ``next()`` returns one level. Single use: one generator per game.
    """

    def __init__(self, specs: tuple[LevelSpec, ...]) -> None:
        """Keep the specifications; nothing is generated yet.

        Args:
            specs: Every level, in play order (see ``Config.levels``).
        """
        self._specs = specs
        self._generated = 0

    def __len__(self) -> int:
        """Return the total number of levels of the game."""
        return len(self._specs)

    def __iter__(self) -> "LevelGenerator":
        """Return itself: the generator is its own iterator."""
        return self

    @property
    def generated(self) -> int:
        """How many levels were generated so far."""
        return self._generated

    def __next__(self) -> Level:
        """Generate the next level.

        Raises:
            StopIteration: All levels were already generated.
            LevelError: The level cannot be generated. It is not
                consumed, so the call can be repeated.
        """
        if self._generated >= len(self._specs):
            raise StopIteration
        spec = self._specs[self._generated]
        try:
            maze = generate_maze(spec.width, spec.height, spec.seed)
        except MazeError as error:
            raise LevelError(str(error)) from error
        level = build_level(maze, spec.max_time, spec.pacgum)
        self._generated += 1
        return level
