import math
import re

from src.ui.renderer import Key, KeyEvent, Renderer
from src.ui.screens.base import Action, Screen
from src.ui.pixel_art import ART_SIZE, GHOST, PACMAN_OPEN, draw_art
from src.ui import theme

FRAME = 14            # gap between the window edge and the blue frame
SIDE = 58             # left / right margin of the content
PANEL_TOP = 150
GHOST_W = 40
PACMAN_R = 22
CAP_H = 52            # keycap height
PAD_CAP = 46          # d-pad keycap size
ARROW_PX = 3

RULES: list[tuple[str, str]] = [
    ("pacman", "Eat every [pacgum] to win the level"),
    ("dot", "Pacgums give you [points]"),
    ("pellet", "Super-pacgums make ghosts [edible]"),
    ("ghost", "Touching a ghost costs [a life]"),
    ("clock", "Finish each level before [time] runs out"),
]

SEPARATORS = ("or", "then")
CONTROLS: list[tuple[str | list[str], str, str]] = [
    ("dpad", "Arrows / WASD", "move"),
    (["P", "or", "ESC"], "P or ESC", "pause"),
    (["C"], "C", "cheat mode on / off"),
    (["I", "F", "L"], "I, F, L", "invincible, freeze, +life"),
    (["V", "N"], "V, N", "speed boost, skip level"),
]
ROW_WEIGHTS = (1.5, 1.0, 1.0, 1.0, 1.0)

ARROW_UP = [
    "...#...",
    "..###..",
    ".#####.",
    "...#...",
    "...#...",
    "...#...",
    "...#...",
]


def _circle(r: Renderer, cx: int, cy: int, rad: int, color: tuple) -> None:
    """Fill a circle with one rectangle per pixel row."""
    for dy in range(-rad, rad + 1):
        half = int(math.sqrt(max(rad * rad - dy * dy, 0)))
        r.fill_rect(cx - half, cy + dy, 2 * half + 1, 1, color)


def _round_rect(r: Renderer, x: int, y: int, w: int, h: int, rad: int,
                color: tuple) -> None:
    """Fill a rectangle with rounded corners."""
    rad = max(0, min(rad, h // 2, w // 2))
    r.fill_rect(x, y + rad, w, h - 2 * rad, color)
    for i in range(rad):
        dy = rad - i - 0.5
        inset = int(rad - math.sqrt(rad * rad - dy * dy))
        r.fill_rect(x + inset, y + i, w - 2 * inset, 1, color)
        r.fill_rect(x + inset, y + h - 1 - i, w - 2 * inset, 1, color)


def _round_box(r: Renderer, x: int, y: int, w: int, h: int, rad: int,
               border: tuple, fill: tuple, thick: int) -> None:
    """Draw a rounded rectangle with a border colour and a fill colour."""
    _round_rect(r, x, y, w, h, rad, border)
    _round_rect(r, x + thick, y + thick, w - 2 * thick, h - 2 * thick,
                max(rad - thick, 0), fill)


def _draw_pacman_art(r: Renderer, cx: int, cy: int) -> None:
    """Draw Pac-Man using the shared pixel art."""
    scale = max(1, (PACMAN_R * 2) // ART_SIZE)
    size = ART_SIZE * scale

    draw_art(r, cx - size // 2, cy - size // 2,
             PACMAN_OPEN, {"Y": theme.YELLOW}, scale)


def _draw_ghost_art(r: Renderer, x: int, cy: int,
                    color: tuple) -> None:
    """Draw a static ghost using the shared pixel art."""
    scale = theme.ART_SCALE
    size = ART_SIZE * scale
    draw_art(r, x, cy - size // 2, GHOST,
             {"R": color, "W": theme.WHITE, "B": theme.BLUE}, scale)


def _spaced_width(r: Renderer, text: str, size: int, gap: int) -> int:
    """Return the width of a text drawn with extra space between letters."""
    widths = [r.text_size(ch, size)[0] for ch in text]
    return sum(widths) + gap * (len(text) - 1)


def _draw_spaced(r: Renderer, x: int, y: int, text: str, color: tuple,
                 size: int, gap: int, center: bool = False) -> None:
    """Draw a text with extra space between the letters."""
    if center:
        x -= _spaced_width(r, text, size, gap) // 2
    for ch in text:
        r.draw_text(x, y, ch, color, size)
        x += r.text_size(ch, size)[0] + gap


class InstructionsScreen(Screen):
    """Static help screen."""

    def handle_key(self, event: KeyEvent) -> Action | None:
        """Go back on ESC, ENTER or SPACE; exit if the window is closed."""
        if event.key is Key.QUIT:
            return Action.EXIT
        if event.key in (Key.ESCAPE, Key.ENTER, Key.SPACE):
            return Action.BACK_TO_MENU
        return None

    def draw(self, renderer: Renderer) -> None:
        """Draw the frame, title, both panels and the footer."""
        w, h = renderer.width, renderer.height
        renderer.fill_rect(0, 0, w, h, theme.SCREEN_BG)
        _round_box(renderer, FRAME, FRAME, w - 2 * FRAME, h - 2 * FRAME,
                   28, theme.NEON, theme.SCREEN_BG, 5)

        title_cy = FRAME + (PANEL_TOP - 20 - FRAME) // 2
        size = theme.FONT_BIG + 10
        _w, title_h = renderer.text_size("H", size)
        _draw_spaced(renderer, w // 2, title_cy - title_h // 2,
                     "INSTRUCTIONS", theme.YELLOW, size, 8, center=True)
        self._draw_decor(renderer, w, title_cy)

        panel_h = h - PANEL_TOP - 170
        gap = 44
        usable = w - 2 * SIDE - gap
        need = max(renderer.text_size(t.replace("[", "").replace("]", ""),
                                      theme.FONT_NORMAL)[0]
                   for _i, t in RULES)
        left_w = min(max(need + 28 + 52 + 22 + 28, int(usable * 0.5)),
                     int(usable * 0.62))
        right_w = usable - left_w
        right_x = SIDE + left_w + gap

        self._draw_panel(renderer, SIDE, PANEL_TOP, left_w, panel_h,
                         "HOW TO PLAY")
        self._draw_rules(renderer, SIDE, PANEL_TOP, panel_h)
        self._draw_panel(renderer, right_x, PANEL_TOP, right_w, panel_h,
                         "CONTROLS")
        self._draw_controls(renderer, right_x, PANEL_TOP, panel_h)

        self._draw_footer(renderer, w, h - 90)

    def _draw_decor(self, r: Renderer, w: int, cy: int) -> None:
        """Draw Pac-Man and dots on the left, dots and ghosts on the right."""
        _draw_pacman_art(r, SIDE + PACMAN_R, cy)
        for i in range(3):
            r.fill_rect(SIDE + 64 + i * 30, cy - 4, 9, 9, theme.YELLOW)
        start = w - SIDE - (3 * 60 + GHOST_W)
        for i in range(3):
            r.fill_rect(start - 85 + i * 30, cy - 4, 9, 9, theme.YELLOW)
        colors = (theme.G_RED, theme.G_PINK, theme.G_CYAN, theme.G_ORANGE)
        for i, color in enumerate(colors):
            _draw_ghost_art(r, start + i * 60, cy, color)

    def _draw_panel(self, r: Renderer, x: int, y: int, w: int, h: int,
                    title: str) -> None:
        """Draw a rounded blue panel with a yellow tab on its top border."""
        _round_box(r, x, y, w, h, 24, theme.NEON, theme.PANEL_BG, 5)
        size = theme.FONT_NORMAL
        text_w = _spaced_width(r, title, size, 4)
        _w, text_h = r.text_size("H", size)
        tab_w, tab_h = text_w + 56, text_h + 18
        _round_rect(r, x + (w - tab_w) // 2, y - tab_h // 2, tab_w, tab_h,
                    14, theme.YELLOW)
        _draw_spaced(r, x + w // 2, y - text_h // 2, title, theme.DARK, size,
                     4, center=True)

    def _draw_rules(self, r: Renderer, x: int, y: int, panel_h: int) -> None:
        """Draw one row per rule: an icon and a sentence."""
        inner_top = y + 56
        row_h = (panel_h - 76) // len(RULES)
        for i, (icon, text) in enumerate(RULES):
            cy = inner_top + i * row_h + row_h // 2
            self._draw_icon(r, icon, x + 28 + 26, cy)
            self._draw_rich(r, x + 28 + 52 + 22, cy, text)

    def _draw_rich(self, r: Renderer, x: int, cy: int, text: str) -> None:
        """Draw a sentence; words in [brackets] are yellow."""
        _w, text_h = r.text_size("H", theme.FONT_NORMAL)
        cursor = x
        for part in re.split(r"(\[.*?\])", text):
            if not part:
                continue
            color = theme.TEXT_NORMAL
            if part.startswith("["):
                part = part[1:-1]
                color = theme.YELLOW
            r.draw_text(cursor, cy - text_h // 2, part, color,
                        theme.FONT_NORMAL)
            cursor += r.text_size(part, theme.FONT_NORMAL)[0]

    def _draw_icon(self, r: Renderer, icon: str, cx: int, cy: int) -> None:
        """Draw an icon centred on (cx, cy)."""
        if icon == "pacman":
            _draw_pacman_art(r, cx, cy)
        elif icon == "ghost":
            size = ART_SIZE * theme.ART_SCALE
            _draw_ghost_art(r, cx - size // 2, cy, theme.G_RED)
        elif icon == "dot":
            r.fill_rect(cx - 6, cy - 6, 20, 20, theme.BROWN)
        elif icon == "pellet":
            _circle(r, cx - 2, cy - 2, 20, theme.BROWN)
            # _round_rect(r, cx - 17, cy - 17, 34, 34, 5, theme.WHITE)
        elif icon == "clock":
            _circle(r, cx, cy, 19, theme.CYAN)
            _circle(r, cx, cy, 15, theme.PANEL_BG)
            r.fill_rect(cx - 1, cy - 10, 3, 12, theme.CYAN)
            r.fill_rect(cx - 1, cy, 9, 3, theme.CYAN)

    def _draw_controls(self, r: Renderer, x: int, y: int,
                       panel_h: int) -> None:
        """Draw keycaps on the left, label and meaning on the right."""
        inner_top = y + 56
        inner_h = panel_h - 76
        total = sum(ROW_WEIGHTS)
        keys_w = 180
        keys_x = x + 28
        label_x = keys_x + keys_w + 16
        top = inner_top
        for (keys, label, meaning), weight in zip(CONTROLS, ROW_WEIGHTS):
            row_h = int(inner_h * weight / total)
            cy = top + row_h // 2
            if isinstance(keys, str):
                self._draw_dpad(r, keys_x, keys_w, cy)
            else:
                self._draw_keys(r, keys_x, cy, keys)
            _w, label_h = r.text_size("H", theme.FONT_NORMAL)
            _w, small_h = r.text_size("H", theme.FONT_SMALL)
            block = label_h + 6 + small_h
            r.draw_text(label_x, cy - block // 2, label, theme.CYAN,
                        theme.FONT_NORMAL)
            r.draw_text(label_x, cy - block // 2 + label_h + 6, meaning,
                        theme.TEXT_NORMAL, theme.FONT_SMALL)
            top += row_h

    def _draw_keys(self, r: Renderer, x: int, cy: int,
                   tokens: list[str]) -> None:
        """Draw keycaps joined by the words 'or' / 'then'."""
        cursor = x
        for token in tokens:
            if token in SEPARATORS:
                width, height = r.text_size(token, theme.FONT_SMALL)
                r.draw_text(cursor + 8, cy - height // 2, token, theme.CYAN,
                            theme.FONT_SMALL)
                cursor += width + 16
            else:
                cursor += self._draw_keycap(r, cursor, cy, token) + 4

    def _draw_keycap(self, r: Renderer, x: int, cy: int,
                     label: str) -> int:
        """Draw one rounded key and return its width."""
        text_w, text_h = r.text_size(label, theme.FONT_NORMAL)
        box_w = max(CAP_H, text_w + 28)
        top = cy - CAP_H // 2
        self._cap_shape(r, x, top, box_w, CAP_H)
        inner_h = CAP_H - 9
        r.draw_text(x + box_w // 2, top + 3 + (inner_h - text_h) // 2,
                    label, theme.WHITE, theme.FONT_NORMAL, center=True)
        return box_w

    def _cap_shape(self, r: Renderer, x: int, y: int, w: int,
                   h: int) -> None:
        """Draw a white rounded key with a dark face and a thicker bottom."""
        _round_rect(r, x, y, w, h, 10, theme.WHITE)
        _round_rect(r, x + 3, y + 3, w - 6, h - 9, 7, theme.KEY_BG)

    def _draw_dpad(self, r: Renderer, x: int, width: int, cy: int) -> None:
        """Draw four arrow keys in a T shape."""
        gap = 4
        step = PAD_CAP + gap
        left = x + (width - (3 * PAD_CAP + 2 * gap)) // 2
        top = cy - (2 * PAD_CAP + gap) // 2
        cells = (("up", 1, 0), ("left", 0, 1), ("down", 1, 1),
                 ("right", 2, 1))
        size = 7 * ARROW_PX
        for direction, col, row in cells:
            kx, ky = left + col * step, top + row * step
            self._cap_shape(r, kx, ky, PAD_CAP, PAD_CAP)
            self._draw_arrow(r, kx + (PAD_CAP - size) // 2,
                             ky + 3 + (PAD_CAP - 9 - size) // 2, direction)

    def _draw_arrow(self, r: Renderer, x: int, y: int,
                    direction: str) -> None:
        """Draw a 7 x 7 pixel arrow by rotating the 'up' bitmap."""
        last = len(ARROW_UP) - 1
        for row, line in enumerate(ARROW_UP):
            for col, char in enumerate(line):
                if char != "#":
                    continue
                if direction == "up":
                    px, py = col, row
                elif direction == "down":
                    px, py = col, last - row
                elif direction == "left":
                    px, py = row, col
                else:
                    px, py = last - row, col
                r.fill_rect(x + px * ARROW_PX, y + py * ARROW_PX,
                            ARROW_PX, ARROW_PX, theme.WHITE)

    def _draw_footer(self, r: Renderer, w: int, cy: int) -> None:
        """Draw the yellow 'back' button between the decorations."""
        text = "ENTER, SPACE OR ESC: BACK"
        size = theme.FONT_NORMAL
        _w, text_h = r.text_size("H", size)
        text_w = _spaced_width(r, text, size, 3)
        left_end = SIDE + 64 + 2 * 30 + 9
        right_start = w - SIDE - (3 * 60 + GHOST_W) - 85
        room = 2 * min(w // 2 - left_end, right_start - w // 2) - 40
        box_w = min(text_w + 80, room)
        box_h = text_h + 28
        _round_rect(r, (w - box_w) // 2, cy - box_h // 2, box_w, box_h,
                    16, theme.YELLOW)
        _draw_spaced(r, w // 2, cy - text_h // 2, text, theme.DARK, size, 3,
                     center=True)
        self._draw_decor(r, w, cy)
