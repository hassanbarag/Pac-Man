from src.ui import theme
from src.ui.protocols import HighscoreStore
from src.ui.renderer import Key, KeyEvent, Renderer
from src.ui.screens.base import Action, Screen

MAX_NAME = 10
BOX_W = 380
BOX_H = 60
CURSOR_PERIOD = 0.5     # seconds between cursor blinks
FAIL_DELAY = 2.0        # seconds the "could not save" message stays


def is_valid_char(char: str) -> bool:
    """Return True for one ASCII letter, digit or space."""
    return len(char) == 1 and char.isascii() and (char.isalnum()
                                                  or char == " ")


class EndScreen(Screen):
    """Shows the final score and asks for the player's name."""

    def __init__(self, store: HighscoreStore) -> None:
        """Create the screen.

        Args:
            store: The highscore system the score is saved to.
        """
        self._store = store
        self._score = 0
        self._victory = False
        self._cheated = False
        self._name = ""
        self._message = ""
        self._save_failed = False
        self._fail_timer = 0.0
        self._time = 0.0

    @property
    def name(self) -> str:
        """The name typed so far."""
        return self._name

    @property
    def score(self) -> int:
        """The final score being shown."""
        return self._score

    @property
    def victory(self) -> bool:
        """True for the Victory screen, False for Game Over."""
        return self._victory

    @property
    def cheated(self) -> bool:
        """True if cheat mode was used (the score is saved as cheated)."""
        return self._cheated

    @property
    def message(self) -> str:
        """The current warning shown to the player (may be empty)."""
        return self._message

    @property
    def save_failed(self) -> bool:
        """True if the last attempt to save the score failed."""
        return self._save_failed

    def set_result(self, score: int, victory: bool,
                   cheated: bool = False) -> None:
        """Tell the screen how the game ended (call before on_enter).

        Args:
            score: The final score.
            victory: True if the player won the game.
            cheated: True if cheat mode was used during the game.
        """
        self._score = max(0, score)
        self._victory = victory
        self._cheated = cheated

    def on_enter(self) -> None:
        """Start with an empty name field."""
        self._name = ""
        self._message = ""
        self._save_failed = False
        self._fail_timer = 0.0
        self._time = 0.0

    def handle_key(self, event: KeyEvent) -> Action | None:
        """Type the name; ENTER saves, ESC skips saving."""
        if event.key is Key.QUIT:
            return Action.EXIT
        if self._save_failed:
            return None   # message is showing, wait for the timer
        if event.key is Key.CHAR:
            self._type(event.char)
        elif event.key is Key.BACKSPACE:
            self._name = self._name[:-1]
        elif event.key is Key.ENTER:
            return self._submit()
        elif event.key is Key.ESCAPE:
            return Action.BACK_TO_MENU
        return None

    def update(self, dt: float) -> Action | None:
        """Blink the cursor; leave after the 'could not save' message."""
        self._time += dt
        if self._save_failed:
            self._fail_timer += dt
            if self._fail_timer >= FAIL_DELAY:
                return Action.BACK_TO_MENU
        return None

    def draw(self, renderer: Renderer) -> None:
        """Draw the title, the score, the name box and the hints."""
        cx = renderer.width // 2
        self._draw_title(renderer, cx)
        renderer.draw_text(cx, 270, f"Final score: {self._score}",
                           theme.TEXT_NORMAL, theme.FONT_BIG, center=True)
        renderer.draw_text(cx, 370, "Enter your name:", theme.TEXT_DIM,
                           theme.FONT_NORMAL, center=True)
        self._draw_name_box(renderer, cx)
        if self._cheated:
            renderer.draw_text(cx, 560, "Cheat mode was used "
                               "(the score is marked as cheat)",
                               theme.ORANGE, theme.FONT_SMALL + 4,
                               center=True)
        if self._save_failed:
            renderer.draw_text(cx, 500, "Could not save the score",
                               theme.TEXT_ERROR, theme.FONT_NORMAL,
                               center=True)
            return
        if self._message:
            renderer.draw_text(cx, 500, self._message, theme.TEXT_ERROR,
                               theme.FONT_SMALL + 4, center=True)
        renderer.draw_text(cx, renderer.height - 50,
                           "ENTER: save    ESC: skip", theme.TEXT_DIM,
                           theme.FONT_SMALL, center=True)

    def _draw_title(self, renderer: Renderer, cx: int) -> None:
        """Draw VICTORY! or GAME OVER."""
        if self._victory:
            renderer.draw_text(cx, 70, "VICTORY!", theme.TEXT_TITLE,
                               theme.FONT_TITLE, center=True)
            renderer.draw_text(cx, 170, "Congratulations, you won!",
                               theme.GREEN, theme.FONT_BIG - 10,
                               center=True)
        else:
            renderer.draw_text(cx, 70, "GAME OVER", theme.TEXT_ERROR,
                               theme.FONT_TITLE, center=True)

    def _type(self, char: str) -> None:
        """Add a character if it is allowed."""
        if not is_valid_char(char) or len(self._name) >= MAX_NAME:
            return
        if char == " " and not self._name:
            return      # no leading space
        self._name += char
        self._message = ""

    def _submit(self) -> Action | None:
        """Save the score under the typed name."""
        name = self._name.strip()
        if not name:
            self._message = "Please type a name (letters, digits, spaces)"
            return None
        try:
            self._store.add(name, self._score, self._cheated)
        except Exception:   # the UI must never crash on a bad store
            self._save_failed = True
            self._fail_timer = 0.0
            return None   # stay here: update() shows the message, then leaves
        return Action.BACK_TO_MENU

    def _draw_name_box(self, renderer: Renderer, cx: int) -> None:
        """Draw the framed text field with a blinking cursor."""
        x = cx - BOX_W // 2
        renderer.draw_rect_outline(x, 420, BOX_W, BOX_H, theme.YELLOW, 3)
        cursor = "_" if int(self._time / CURSOR_PERIOD) % 2 == 0 else " "
        renderer.draw_text(x + 16, 432, self._name + cursor,
                           theme.TEXT_NORMAL, theme.FONT_BIG - 10)
        renderer.draw_text(x + BOX_W - 16 - 40, 440,
                           f"{len(self._name)}/{MAX_NAME}", theme.TEXT_DIM,
                           theme.FONT_SMALL)
