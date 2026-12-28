import math

from src.ui import theme
from src.ui.pixel_art import (ART_SIZE, GHOST, PACMAN_CLOSED, PACMAN_OPEN,
                              draw_art)
from src.ui.protocols import HighscoreEntry, HighscoreStore
from src.ui.renderer import Key, KeyEvent, Renderer
from src.ui.screens.base import Action, Screen
from src.ui.screens.highscores import format_entry, load_top

GHOST_COLORS = theme.GHOST_COLORS
GHOST_GAP = 60  # distance between sprites in the chase row
MOUTH_PERIOD = 0.15  # seconds between mouth open/close
BOB_AMPLITUDE = 10  # pixels each sprite moves up and down
BOB_SPEED = 6.0  # bobbing speed (radians per second)
BOB_PHASE = 0.7  # delay between neighbours; 0.0 = all move together
PREVIEW_COUNT = 3  # scores shown in the panel

WALL_THICK = 4  # thickness of the blue maze walls
BUTTON_WIDTH = 480  # width of each menu button
BUTTON_HEIGHT = 64  # height of each menu button
BUTTON_GAP = 28  # empty space between two buttons
BUTTON_THICK = 3  # thickness of the button outline
PANEL_FILL = (18, 18, 58)  # dark blue inside buttons and score panel


class MainMenuScreen(Screen):
    """Title, big Pac-Man, spaced menu buttons, chase row and top scores."""

    ITEMS: list[tuple[str, Action]] = [
        ("Start Game", Action.START_GAME),
        ("View Highscores", Action.SHOW_HIGHSCORES),
        ("Instructions", Action.SHOW_INSTRUCTIONS),
        ("Exit", Action.EXIT),
    ]

    def __init__(self, store: HighscoreStore | None = None) -> None:
        """Create the menu with the first item selected."""
        self._store = store
        self._top: list[HighscoreEntry] = []
        self._selected = 0
        self._time = 0.0

    @property
    def selected(self) -> int:
        """Index of the highlighted menu item."""
        return self._selected

    @property
    def top_scores(self) -> list[HighscoreEntry]:
        """The scores previewed in the panel."""
        return self._top

    def on_enter(self) -> None:
        """Start on the first item and refresh the score preview."""
        self._selected = 0
        if self._store is not None:
            self._top = load_top(self._store, PREVIEW_COUNT)

    def handle_key(self, event: KeyEvent) -> Action | None:
        """Move the selection with UP/DOWN; choose with ENTER or SPACE."""
        count = len(self.ITEMS)
        if event.key is Key.QUIT:
            return Action.EXIT
        if event.key is Key.UP:
            self._selected = (self._selected - 1) % count
        elif event.key is Key.DOWN:
            self._selected = (self._selected + 1) % count
        elif event.key in (Key.ENTER, Key.SPACE):
            return self.ITEMS[self._selected][1]
        return None

    def update(self, dt: float) -> None:
        """Advance the animation clock."""
        self._time += dt

    def draw(self, renderer: Renderer) -> None:
        """Draw walls, title, big Pac-Man, buttons, chase row and scores."""
        width, height = renderer.width, renderer.height
        menu_cx = int(width * 0.58)
        menu_top = int(height * 0.21)
        menu_height = (len(self.ITEMS) * BUTTON_HEIGHT
                       + (len(self.ITEMS) - 1) * BUTTON_GAP)

        self._draw_maze_walls(renderer)
        renderer.draw_text(width // 2, 60, "Pac-Man", theme.TEXT_TITLE,
                           theme.FONT_TITLE, center=True)
        self._draw_big_pacman(renderer, menu_top + menu_height // 2)
        self._draw_items(renderer, menu_cx, menu_top)
        self._draw_chase_row(renderer, menu_cx,
                             menu_top + menu_height + 45)
        if self._store is not None:
            self._draw_scores_panel(renderer)
        renderer.draw_text(width // 2, height - 50,
                           "UP/DOWN or W/S: choose " "ENTER or SPACE: select",
                           theme.TEXT_DIM, theme.FONT_SMALL, center=True)

    # internals
    @staticmethod
    def _draw_polyline(renderer: Renderer,
                       points: list[tuple[int, int]]) -> None:
        """Draw connected wall segments with square, gap-free corners."""
        half = WALL_THICK // 2
        for (x1, y1), (x2, y2) in zip(points, points[1:]):
            renderer.draw_line(x1, y1, x2, y2, theme.BLUE, WALL_THICK)
        for x, y in points:
            renderer.fill_rect(x - half, y - half, WALL_THICK, WALL_THICK,
                               theme.BLUE)

    def _draw_maze_walls(self, renderer: Renderer) -> None:
        """Draw maze-like blue walls in the corners and along the bottom."""
        w, h = renderer.width, renderer.height
        m = 20
        arm_x, arm_y = int(w * 0.15), int(h * 0.11)
        down = int(h * 0.24)
        # top-left and top-right corner walls
        self._draw_polyline(renderer, [(m, m + down), (m, m),
                                       (m + arm_x, m),
                                       (m + arm_x, m + arm_y)])
        self._draw_polyline(renderer, [(w - m, m + down), (w - m, m),
                                       (w - m - arm_x, m),
                                       (w - m - arm_x, m + arm_y)])
        # bottom frame (starts below the chase row)
        top = int(h * 0.70)
        self._draw_polyline(renderer, [(m, top), (m, h - m),
                                       (w - m, h - m), (w - m, top)])
        # small wall blocks (maze feeling)
        renderer.draw_rect_outline(int(w * 0.06), int(h * 0.15),
                                   int(w * 0.07), int(h * 0.05),
                                   theme.BLUE, WALL_THICK)
        renderer.draw_rect_outline(int(w * 0.87), int(h * 0.15),
                                   int(w * 0.07), int(h * 0.05),
                                   theme.BLUE, WALL_THICK)
        renderer.draw_rect_outline(int(w * 0.88), int(h * 0.7),
                                   int(w * 0.07), int(h * 0.17),
                                   theme.BLUE, WALL_THICK)

    def _draw_big_pacman(self, renderer: Renderer, center_y: int) -> None:
        """Draw a big animated Pac-Man on the left, with dots in front."""
        width, height = renderer.width, renderer.height
        scale = max(1, int(min(width * 0.14, height * 0.2)) // ART_SIZE)
        size = ART_SIZE * scale
        x = int(width * 0.10)
        y = center_y - size // 2
        mouth_open = int(self._time / MOUTH_PERIOD) % 2 == 0
        art = PACMAN_OPEN if mouth_open else PACMAN_CLOSED
        draw_art(renderer, x, y, art, {"Y": theme.YELLOW}, scale)
        dot = 10
        for i in range(3):
            renderer.fill_rect(x + size + 30 + i * 28, center_y - dot // 2,
                               dot, dot, theme.TEXT_SELECTED)

    def _bob(self, index: int) -> int:
        """Return the vertical offset (-10..+10 px) of one sprite."""
        angle = self._time * BOB_SPEED + index * BOB_PHASE
        return int(round(BOB_AMPLITUDE * math.sin(angle)))

    def _draw_chase_row(self, renderer: Renderer, cx: int, y: int) -> None:
        """Draw ghosts and Pac-Man bobbing under the buttons."""
        scale = theme.ART_SCALE
        count = len(GHOST_COLORS)
        art_w = ART_SIZE * scale
        total = count * GHOST_GAP + 20 + art_w
        start = cx - total // 2

        sprites = [(start + i * GHOST_GAP, GHOST,
                    {"R": color, "W": theme.WHITE, "B": theme.BLUE})
                   for i, color in enumerate(GHOST_COLORS)]
        mouth_open = int(self._time / MOUTH_PERIOD) % 2 == 0
        pacman = PACMAN_OPEN if mouth_open else PACMAN_CLOSED
        sprites.append((start + count * GHOST_GAP + 20, pacman,
                        {"Y": theme.YELLOW}))
        for i, (x, art, palette) in enumerate(sprites):
            draw_art(renderer, x, y + self._bob(i), art, palette, scale)

    def _draw_items(self, renderer: Renderer, cx: int, top: int) -> None:
        """Draw each entry as a spaced button; the chosen one is yellow."""
        box_x = cx - BUTTON_WIDTH // 2
        for i, (label, _action) in enumerate(self.ITEMS):
            box_y = top + i * (BUTTON_HEIGHT + BUTTON_GAP)
            chosen = i == self._selected
            if chosen:
                renderer.fill_rect(box_x, box_y, BUTTON_WIDTH, BUTTON_HEIGHT,
                                   theme.YELLOW)
                text_color = theme.BACKGROUND
            else:
                renderer.fill_rect(box_x, box_y, BUTTON_WIDTH, BUTTON_HEIGHT,
                                   PANEL_FILL)
                renderer.draw_rect_outline(box_x, box_y, BUTTON_WIDTH,
                                           BUTTON_HEIGHT, theme.BLUE,
                                           BUTTON_THICK)
                text_color = theme.TEXT_NORMAL
            _text_w, text_h = renderer.text_size(label, theme.FONT_BIG)
            renderer.draw_text(cx, box_y + (BUTTON_HEIGHT - text_h) // 2,
                               label, text_color, theme.FONT_BIG, center=True)
            if chosen:
                size = ART_SIZE * 2
                draw_art(renderer, box_x + 20,
                         box_y + (BUTTON_HEIGHT - size) // 2,
                         PACMAN_OPEN, {"Y": theme.BACKGROUND}, 2)

    def _draw_scores_panel(self, renderer: Renderer) -> None:
        """Draw the bottom-left panel with the best few scores."""
        x = int(renderer.width * 0.06)
        y = int(renderer.height * 0.74)
        w = int(renderer.width * 0.30)
        h = int(renderer.height * 0.17)
        renderer.fill_rect(x, y, w, h, PANEL_FILL)
        renderer.draw_rect_outline(x, y, w, h, theme.BLUE, BUTTON_THICK)
        pad = 24
        renderer.draw_text(x + pad, y + 14, "Top scores", theme.TEXT_SELECTED,
                           theme.FONT_SMALL + 8)
        if not self._top:
            renderer.draw_text(x + pad, y + 54, "No scores yet",
                               theme.TEXT_DIM, theme.FONT_SMALL + 4)
        for i, entry in enumerate(self._top):
            renderer.draw_text(x + pad, y + 54 + i * 28,
                               format_entry(i + 1, entry), theme.TEXT_NORMAL,
                               theme.FONT_SMALL + 8)
