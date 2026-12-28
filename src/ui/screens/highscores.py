from src.ui import theme
from src.ui.protocols import HighscoreEntry, HighscoreStore
from src.ui.renderer import Key, KeyEvent, Renderer
from src.ui.screens.base import Action, Screen

MAX_SHOWN = 10


def format_entry(rank: int, entry: HighscoreEntry) -> str:
    """Return one table line, e.g. ``1. hassan - 1000 pts``.

    A score earned with cheat mode ends with ``(cheated)``.
    """
    line = f"{rank}. {entry.name} - {entry.score} pts"
    return f"{line} (cheated)" if entry.cheated else line


def load_top(store: HighscoreStore,
             limit: int = MAX_SHOWN) -> list[HighscoreEntry]:
    """Read the best scores without ever crashing the UI.

    Args:
        store: Where the scores come from.
        limit: Maximum number of entries to return.

    Returns:
        Up to ``limit`` entries, or an empty list if loading failed.
    """
    try:
        entries = store.load()
    except Exception:  # the UI must never crash because of a bad store
        return []
    return list(entries[:limit])


class HighscoreScreen(Screen):
    """Shows the top 10 scores with player names."""

    def __init__(self, store: HighscoreStore) -> None:
        """Create the screen.

        Args:
            store: The highscore system to read from.
        """
        self._store = store
        self._entries: list[HighscoreEntry] = []

    @property
    def entries(self) -> list[HighscoreEntry]:
        """The entries currently displayed."""
        return self._entries

    def on_enter(self) -> None:
        """Reload the scores each time the screen opens."""
        self._entries = load_top(self._store)

    def handle_key(self, event: KeyEvent) -> Action | None:
        """Go back on ESC, ENTER or SPACE; exit if the window is closed."""
        if event.key is Key.QUIT:
            return Action.EXIT
        if event.key in (Key.ESCAPE, Key.ENTER, Key.SPACE):
            return Action.BACK_TO_MENU
        return None

    def draw(self, renderer: Renderer) -> None:
        """Draw the title, the table and the help line."""
        cx = renderer.width // 2
        renderer.draw_text(cx, 40, "Highscores", theme.TEXT_TITLE,
                           theme.FONT_BIG + 10, center=True)
        if not self._entries:
            renderer.draw_text(cx, 300, "No scores yet", theme.TEXT_DIM,
                               theme.FONT_NORMAL, center=True)
        for i, entry in enumerate(self._entries):
            color = theme.TEXT_SELECTED if i == 0 else theme.TEXT_NORMAL
            renderer.draw_text(cx, 140 + i * 46,
                               format_entry(i + 1, entry), color,
                               theme.FONT_NORMAL, center=True)
        renderer.draw_text(cx, renderer.height - 50,
                           "ENTER, SPACE or ESC: back", theme.TEXT_DIM,
                           theme.FONT_SMALL, center=True)
