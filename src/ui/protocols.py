from dataclasses import dataclass
from enum import Enum, auto
from typing import Protocol

# The shared types live in src.logic.core.types; they are re-exported here so
# the UI keeps importing them from one place.
from src.logic.core.types import (WALL_ALL, WALL_E, WALL_N, WALL_S, WALL_W,
                                  Cell, Direction, Maze)

__all__ = [
    "WALL_ALL", "WALL_E", "WALL_N", "WALL_S", "WALL_W", "Cell", "Direction",
    "Maze", "GameState", "GhostView", "HighscoreEntry", "GameView",
    "HighscoreStore",
]


class GameState(Enum):
    """High-level state of a running game."""

    PLAYING = auto()
    PAUSED = auto()
    GAME_OVER = auto()
    VICTORY = auto()


@dataclass(frozen=True)
class GhostView:
    """What the UI needs to draw one ghost.

    Attributes:
        x: Horizontal position in cell coordinates.
        y: Vertical position in cell coordinates.
        index: Ghost number 0-3 (the UI picks its color from it).
        edible: True while the ghost can be eaten (draw it "scared").
        eaten: True while it waits to respawn (draw it dim or hide it).
    """

    x: float
    y: float
    index: int
    edible: bool = False
    eaten: bool = False


@dataclass(frozen=True)
class HighscoreEntry:
    """One line of the highscore table.

    Attributes:
        name: The player's name.
        score: The final score.
        cheated: True if cheat mode was used during that game.
    """

    name: str
    score: int
    cheated: bool = False


class GameView(Protocol):
    """Everything the UI reads from, and asks of, the game."""

    # read-only data
    @property
    def state(self) -> GameState:
        """Current state of the game."""

    @property
    def score(self) -> int:
        """Current score."""

    @property
    def lives(self) -> int:
        """Remaining lives."""

    @property
    def level(self) -> int:
        """Current level number, starting at 1."""

    @property
    def total_levels(self) -> int:
        """Number of levels in the game."""

    @property
    def time_left(self) -> float:
        """Seconds left to finish the current level."""

    @property
    def cheat_active(self) -> bool:
        """True when cheat mode is on."""

    @property
    def cheat_used(self) -> bool:
        """True once cheat mode was turned on during this game."""

    @property
    def invincible(self) -> bool:
        """Cheat: True while the player cannot lose a life."""

    @property
    def frozen(self) -> bool:
        """Cheat: True while the ghosts are frozen."""

    @property
    def speed_boost(self) -> bool:
        """Cheat: True while the player moves faster."""

    @property
    def maze(self) -> Maze:
        """Wall bitmask grid, ``maze[y][x]``."""

    @property
    def player_pos(self) -> tuple[float, float]:
        """Player position in cell coordinates."""

    @property
    def ghosts(self) -> list[GhostView]:
        """The four ghosts."""

    @property
    def pacgums(self) -> frozenset[Cell]:
        """Cells that still hold a small pacgum."""

    @property
    def super_pacgums(self) -> frozenset[Cell]:
        """Cells that still hold a super-pacgum."""

    # actions the UI can request
    def update(self, dt: float) -> None:
        """Advance the game by ``dt`` seconds."""

    def move(self, direction: Direction) -> None:
        """Ask the player to head in ``direction``."""

    def pause(self) -> None:
        """Pause the game."""

    def resume(self) -> None:
        """Resume a paused game."""

    def toggle_cheat(self) -> None:
        """Turn cheat mode on or off."""

    def skip_level(self) -> None:
        """Cheat: win the current level immediately."""

    def toggle_invincible(self) -> None:
        """Cheat: turn invincibility on or off."""

    def toggle_freeze(self) -> None:
        """Cheat: freeze or unfreeze the ghosts."""

    def toggle_speed(self) -> None:
        """Cheat: turn the speed boost on or off."""

    def add_life(self) -> None:
        """Cheat: give the player one extra life."""


class HighscoreStore(Protocol):
    """What the UI needs from the highscore system."""

    def load(self) -> list[HighscoreEntry]:
        """Return the top scores, best first (at most 10)."""

    def add(self, name: str, score: int, cheated: bool = False) -> None:
        """Record a score (and whether cheats were used) and persist it."""
