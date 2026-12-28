from src.ui import theme
from src.ui.pixel_art import ART_SIZE, PACMAN_OPEN, draw_art
from src.ui.renderer import Key, KeyEvent, Renderer
from src.ui.screens.base import Action, Screen

PANEL_W = 520
PANEL_H = 300


class PauseScreen(Screen):
    """A small menu drawn on top of the frozen game."""

    ITEMS: list[tuple[str, Action]] = [
        ("Resume the game", Action.RESUME),
        ("Return to the main menu", Action.BACK_TO_MENU),
    ]

    def __init__(self, background: Screen) -> None:
        """Create the pause menu.

        Args:
            background: The screen drawn behind the menu (the game).
        """
        self._background = background
        self._selected = 0

    @property
    def selected(self) -> int:
        """Index of the highlighted item."""
        return self._selected

    def on_enter(self) -> None:
        """Start on 'Resume' every time."""
        self._selected = 0

    def handle_key(self, event: KeyEvent) -> Action | None:
        """Move with UP/DOWN, choose with ENTER/SPACE, resume with ESC/P."""
        count = len(self.ITEMS)
        if event.key is Key.QUIT:
            return Action.EXIT
        if event.key is Key.UP:
            self._selected = (self._selected - 1) % count
        elif event.key is Key.DOWN:
            self._selected = (self._selected + 1) % count
        elif event.key in (Key.ENTER, Key.SPACE):
            return self.ITEMS[self._selected][1]
        elif event.key is Key.ESCAPE:
            return Action.RESUME
        elif event.key is Key.CHAR and event.char.lower() == "p":
            return Action.RESUME
        return None

    def draw(self, renderer: Renderer) -> None:
        """Draw the frozen game, then the pause panel on top."""
        self._background.draw(renderer)
        x = (renderer.width - PANEL_W) // 2
        y = (renderer.height - PANEL_H) // 2
        cx = renderer.width // 2
        renderer.fill_rect(x, y, PANEL_W, PANEL_H, theme.BLACK)
        renderer.draw_rect_outline(x, y, PANEL_W, PANEL_H, theme.YELLOW, 3)
        renderer.draw_text(cx, y + 30, "Paused", theme.TEXT_TITLE,
                           theme.FONT_BIG, center=True)
        for i, (label, _action) in enumerate(self.ITEMS):
            top = y + 120 + i * 60
            chosen = i == self._selected
            color = theme.TEXT_SELECTED if chosen else theme.TEXT_NORMAL
            renderer.draw_text(cx, top, label, color, theme.FONT_NORMAL,
                               center=True)
            if chosen:
                width, height = renderer.text_size(label, theme.FONT_NORMAL)
                size = ART_SIZE * 2
                draw_art(renderer, cx - width // 2 - size - 16,
                         top + (height - size) // 2, PACMAN_OPEN,
                         {"Y": theme.YELLOW}, 2)
        renderer.draw_text(cx, y + PANEL_H - 40,
                           "UP/DOWN or W/S + ENTER     ESC or P: resume",
                           theme.TEXT_DIM, theme.FONT_SMALL, center=True)
