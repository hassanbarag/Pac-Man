from abc import ABC, abstractmethod
from enum import Enum, auto

from src.ui.renderer import KeyEvent, Renderer


class Action(Enum):
    """What a screen can ask the application to do next.

    A screen only returns an action; ``src/ui/app.py`` carries it out.
    """

    START_GAME = auto()
    SHOW_HIGHSCORES = auto()
    SHOW_INSTRUCTIONS = auto()
    BACK_TO_MENU = auto()
    PAUSE = auto()
    RESUME = auto()
    GAME_OVER = auto()
    VICTORY = auto()
    EXIT = auto()


class Screen(ABC):
    """One screen of the UI (menu, game view, pause, ...)."""

    def on_enter(self) -> None:
        """Prepare the screen each time it becomes the active one."""

    @abstractmethod
    def handle_key(self, event: KeyEvent) -> Action | None:
        """React to a key press.

        Returns:
            An ``Action`` if the application must do something, else None.
        """

    def update(self, dt: float) -> Action | None:
        """Advance the animations and the logic by ``dt`` seconds.

        Returns:
            An ``Action`` if the application must react (e.g. the game
            ended), else None.
        """
        return None

    @abstractmethod
    def draw(self, renderer: Renderer) -> None:
        """Draw the whole screen (the caller clears and presents)."""
