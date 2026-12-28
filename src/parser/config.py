from dataclasses import dataclass
from typing import Any

from .levels import LevelSpec, resolve_levels
from .settings import GameSettings, LevelSettings


@dataclass(frozen=True)
class Config:
    """The whole configuration: the game rules and the levels.

    Attributes:
        game: Lives, points, timings and highscore file.
        levels: Every level with all its values set (at least ten).
    """

    game: GameSettings
    levels: tuple[LevelSpec, ...]

    @classmethod
    def from_data(cls, data: dict[str, Any]) -> "Config":
        """Build the configuration from the flat JSON object.

        Args:
            data: The keys read from the file; invalid or missing ones
                take their default.

        Returns:
            The validated configuration.
        """
        game = GameSettings.model_validate(data)
        level_settings = LevelSettings.model_validate(data)
        return cls(game=game, levels=resolve_levels(level_settings, game))

    @staticmethod
    def key_names() -> tuple[str, ...]:
        """Return every key the configuration file understands."""
        return (*GameSettings.model_fields, *LevelSettings.model_fields)
