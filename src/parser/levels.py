from dataclasses import dataclass

from src.default_values import (
    DEFAULT_HEIGHT,
    DEFAULT_WIDTH,
    MIN_LEVELS,
    RANDOM_SEED,
)

from .settings import GameSettings, LevelSettings


@dataclass(frozen=True)
class LevelSpec:
    """Everything needed to generate one level.

    Attributes:
        width: Maze width in cells.
        height: Maze height in cells.
        seed: Maze seed (0 means random).
        max_time: Seconds allowed to finish the level.
        pacgum: Pacgums of the level (common to every level for now).
    """

    width: int
    height: int
    seed: int
    max_time: int
    pacgum: int


def resolve_levels(levels: LevelSettings,
                   game: GameSettings) -> tuple[LevelSpec, ...]:
    """Return the specification of every level, at least ``MIN_LEVELS``.

    Missing values use the common ones or, for the size, the defaults.

    Args:
        levels: The written levels and their common settings; the common
            seed is only for level 1, the others are random.
        game: Game rules (provides the default time per level).

    Returns:
        One ``LevelSpec`` per level, in play order.
    """
    entries = levels.levels
    specs: list[LevelSpec] = []
    for index in range(max(MIN_LEVELS, len(entries))):
        entry = entries[index] if index < len(entries) else None
        fixed_seed = levels.seed if index == 0 else RANDOM_SEED
        specs.append(LevelSpec(
            width=_pick(entry.width if entry else None, DEFAULT_WIDTH),
            height=_pick(entry.height if entry else None, DEFAULT_HEIGHT),
            seed=_pick(entry.seed if entry else None, fixed_seed),
            max_time=_pick(entry.level_max_time if entry else None,
                           game.level_max_time),
            pacgum=levels.pacgum,
        ))
    return tuple(specs)


def _pick(value: int | None, default: int) -> int:
    """Return *value*, or *default* when it is not set."""
    return default if value is None else value
