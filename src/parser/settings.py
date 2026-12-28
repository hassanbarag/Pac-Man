import logging
from typing import Any

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    ValidationError,
    ValidationInfo,
    ValidatorFunctionWrapHandler,
    field_validator,
)

from src.default_values import (
    DEFAULT_EDIBLE_DURATION,
    DEFAULT_GHOST_RESPAWN_DELAY,
    DEFAULT_HIGHSCORE_FILENAME,
    DEFAULT_LEVEL_MAX_TIME,
    DEFAULT_LIVES,
    DEFAULT_PACGUM,
    DEFAULT_POINTS_PER_GHOST,
    DEFAULT_POINTS_PER_PACGUM,
    DEFAULT_POINTS_PER_SUPER_PACGUM,
    DEFAULT_SEED,
    MAX_EFFECT_TIME,
    MAX_LEVELS,
    MAX_LIVES,
    MAX_POINTS,
    MAX_SEED,
    MAX_SIDE,
    MAX_TIME,
    MIN_EFFECT_TIME,
    MIN_LIVES,
    MIN_SIDE,
    MIN_TIME,
)

logger = logging.getLogger(__name__)


class _FallbackModel(BaseModel):
    """Model whose invalid fields fall back to their defaults.

    Unknown keys are ignored, so several models can read one JSON object.
    """

    model_config = ConfigDict(extra="ignore", strict=True)

    @field_validator("*", mode="wrap")
    @classmethod
    def _fall_back(cls, value: Any, handler: ValidatorFunctionWrapHandler,
                   info: ValidationInfo) -> Any:
        """Validate one field, using its default if validation fails."""
        try:
            return handler(value)
        except ValidationError as error:
            name = str(info.field_name)
            default = cls.model_fields[name].get_default(
                call_default_factory=True)
            prefix = (info.context or {}).get("prefix", "")
            logger.warning(
                "Config: invalid '%s%s' (%s); using %s.",
                prefix, name, error.errors()[0]["msg"],
                "the global value" if default is None else repr(default))
            return default


class LevelConfig(_FallbackModel):
    """Settings of one entry of ``levels``.

    A missing value stays None until ``resolve_levels`` fills it in.
    """

    width: int | None = Field(None, ge=MIN_SIDE, le=MAX_SIDE)
    height: int | None = Field(None, ge=MIN_SIDE, le=MAX_SIDE)
    seed: int | None = Field(None, ge=0, le=MAX_SEED)
    level_max_time: int | None = Field(None, ge=MIN_TIME, le=MAX_TIME)


class GameSettings(_FallbackModel):
    """What rules the game: lives, points, timings and highscore file."""

    # ``pacgum`` (pacgums per level) belongs to LevelSettings.

    highscore_filename: str = Field(
        DEFAULT_HIGHSCORE_FILENAME, pattern=r"^[^\x00]*[^/\\\x00]\.json$")
    lives: int = Field(DEFAULT_LIVES, ge=MIN_LIVES, le=MAX_LIVES)
    points_per_pacgum: int = Field(
        DEFAULT_POINTS_PER_PACGUM, ge=0, le=MAX_POINTS)
    points_per_super_pacgum: int = Field(
        DEFAULT_POINTS_PER_SUPER_PACGUM, ge=0, le=MAX_POINTS)
    points_per_ghost: int = Field(
        DEFAULT_POINTS_PER_GHOST, ge=0, le=MAX_POINTS)
    level_max_time: int = Field(DEFAULT_LEVEL_MAX_TIME, ge=MIN_TIME,
                                le=MAX_TIME)
    edible_duration: int = Field(
        DEFAULT_EDIBLE_DURATION, ge=MIN_EFFECT_TIME, le=MAX_EFFECT_TIME)
    ghost_respawn_delay: int = Field(
        DEFAULT_GHOST_RESPAWN_DELAY, ge=MIN_EFFECT_TIME,
        le=MAX_EFFECT_TIME)


class LevelSettings(_FallbackModel):
    """What all the levels share (seed, pacgums) and the list of levels.

    The size is not shared: it is written in each ``levels`` entry.
    """

    seed: int = Field(DEFAULT_SEED, ge=0, le=MAX_SEED)
    pacgum: int = Field(DEFAULT_PACGUM, ge=1, le=MAX_SIDE * MAX_SIDE)
    levels: list[LevelConfig] = Field(default_factory=list)

    @field_validator("levels", mode="before")
    @classmethod
    def _parse_levels(cls, value: Any) -> Any:
        """Validate each level entry, keeping its position in the list."""
        if not isinstance(value, list):
            return value  # reported by the fallback validator
        if len(value) > MAX_LEVELS:
            logger.warning("Config: only the first %d levels are used.",
                           MAX_LEVELS)
        levels = []
        for index, entry in enumerate(value[:MAX_LEVELS]):
            if not isinstance(entry, (dict, LevelConfig)):
                logger.warning(
                    "Config: 'levels[%d]' is not an object; using the global "
                    "values.", index)
                entry = {}
            levels.append(LevelConfig.model_validate(
                entry, context={"prefix": f"levels[{index}]."}))
        return levels
