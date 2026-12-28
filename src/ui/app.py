from collections.abc import Callable
import sys

from src.ui import theme
from src.ui.protocols import GameView, HighscoreStore
from src.ui.renderer import KeyEvent, Renderer
from src.ui.screens.base import Action, Screen
from src.ui.screens.end_screen import EndScreen
from src.ui.screens.game_view import GameViewScreen
from src.ui.screens.highscores import HighscoreScreen
from src.ui.screens.instructions import InstructionsScreen
from src.ui.screens.main_menu import MainMenuScreen
from src.ui.screens.pause import PauseScreen

MAX_DT = 0.1            # never advance the game by more than this at once
NOTICE_MAX = 70         # longest error text shown on the menu


class App:
    """Owns the screens and decides which one is active."""

    def __init__(self, game_factory: Callable[[], GameView],
                 store: HighscoreStore) -> None:
        """Create the application (no window is opened yet).

        Args:
            game_factory: Builds a fresh game each time one is started.
            store: The highscore system.
        """
        self._factory = game_factory
        self._menu = MainMenuScreen(store)
        self._highscores = HighscoreScreen(store)
        self._instructions = InstructionsScreen()
        self._end = EndScreen(store)
        self._game_screen: GameViewScreen | None = None
        self._pause_screen: PauseScreen | None = None
        self._current: Screen = self._menu
        self._running = True
        self._notice = ""
        self._menu.on_enter()

    @property
    def current(self) -> Screen:
        """The screen that is active right now."""
        return self._current

    @property
    def running(self) -> bool:
        """False once the player asked to exit."""
        return self._running

    @property
    def notice(self) -> str:
        """The last error message shown on the menu (may be empty)."""
        return self._notice

    @property
    def game(self) -> GameView | None:
        """The game in progress, or None when in the menus."""
        return self._game_screen.game if self._game_screen else None

    def handle_key(self, event: KeyEvent) -> None:
        """Give a key press to the active screen."""
        self._dispatch(self._current.handle_key(event))

    def update(self, dt: float) -> None:
        """Advance the active screen by ``dt`` seconds."""
        self._dispatch(self._current.update(min(dt, MAX_DT)))

    def draw(self, renderer: Renderer) -> None:
        """Draw the active screen."""
        renderer.clear()
        self._current.draw(renderer)
        if self._notice and self._current is self._menu:
            renderer.draw_text(20, 20, self._notice[:NOTICE_MAX],
                               theme.TEXT_ERROR, theme.FONT_SMALL)

    def run(self) -> None:
        """Open the window and run until the player exits.

        An error prints one message, never a traceback, and closes it.
        """
        try:
            renderer = Renderer()
        except Exception as error:   # e.g. no display available
            print(f"Error: cannot open the game window: {error}",
                  file=sys.stderr)
            return
        try:
            while self._running:
                dt = renderer.tick()
                for event in renderer.poll_events():
                    self.handle_key(event)
                self.update(dt)
                self.draw(renderer)
                renderer.present()
        except KeyboardInterrupt:
            pass   # Ctrl+C is a normal way to leave
        except Exception as error:   # the game must never show a traceback
            print(f"Error: the game stopped unexpectedly: {error}",
                  file=sys.stderr)
        finally:
            renderer.close()

    # -- internals ------------------------------------------------------

    def _switch(self, screen: Screen) -> None:
        """Make ``screen`` the active one."""
        self._current = screen
        screen.on_enter()

    def _dispatch(self, action: Action | None) -> None:
        """Do what a screen asked for."""
        if action is None:
            return
        if action is Action.EXIT:
            self._running = False
        elif action is Action.START_GAME:
            self._start_game()
        elif action is Action.SHOW_HIGHSCORES:
            self._switch(self._highscores)
        elif action is Action.SHOW_INSTRUCTIONS:
            self._switch(self._instructions)
        elif action is Action.BACK_TO_MENU:
            self._game_screen = None
            self._pause_screen = None
            self._notice = ""
            self._switch(self._menu)
        elif action is Action.PAUSE:
            self._pause()
        elif action is Action.RESUME:
            self._resume()
        elif action in (Action.GAME_OVER, Action.VICTORY):
            self._finish(action is Action.VICTORY)

    def _start_game(self) -> None:
        """Build a new game; on failure stay on the menu with a notice."""
        try:
            game = self._factory()
        except Exception as error:   # e.g. the maze generator failed
            self._notice = f"Could not start the game: {error}"
            return
        self._notice = ""
        self._game_screen = GameViewScreen(game)
        self._pause_screen = PauseScreen(self._game_screen)
        self._switch(self._game_screen)

    def _pause(self) -> None:
        """Freeze the game and show the pause menu."""
        if self._game_screen and self._pause_screen:
            self._game_screen.game.pause()
            self._switch(self._pause_screen)

    def _resume(self) -> None:
        """Unfreeze the game and go back to it."""
        if self._game_screen:
            self._game_screen.game.resume()
            self._current = self._game_screen

    def _finish(self, victory: bool) -> None:
        """Show the Game Over / Victory screen with the final score."""
        if self._game_screen:
            game = self._game_screen.game
            self._end.set_result(game.score, victory, game.cheat_used)
            self._switch(self._end)


def run_ui(game_factory: Callable[[], GameView],
           store: HighscoreStore) -> None:
    """Run the whole UI (the one call the main program needs)."""
    App(game_factory, store).run()
