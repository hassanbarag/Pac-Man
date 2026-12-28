from dataclasses import dataclass
from enum import Enum, auto
import pygame
import os

from src.ui import theme
from src.ui.theme import Color


class Key(Enum):
    """Library-independent keys that the UI cares about."""

    UP = auto()
    DOWN = auto()
    LEFT = auto()
    RIGHT = auto()
    ENTER = auto()
    ESCAPE = auto()
    SPACE = auto()
    BACKSPACE = auto()
    CHAR = auto()  # any printable character (see KeyEvent.char)
    QUIT = auto()  # window close button


@dataclass(frozen=True)
class KeyEvent:
    """A key press.

    Attributes:
        key: Which logical key was pressed.
        char: The typed character when ``key`` is ``Key.CHAR``.
    """

    key: Key
    char: str = ""


# pygame key code -> logical key (arrows and WASD both move).
_KEY_MAP: dict[int, Key] = {
    pygame.K_UP: Key.UP,
    pygame.K_w: Key.UP,
    pygame.K_DOWN: Key.DOWN,
    pygame.K_s: Key.DOWN,
    pygame.K_LEFT: Key.LEFT,
    pygame.K_a: Key.LEFT,
    pygame.K_RIGHT: Key.RIGHT,
    pygame.K_d: Key.RIGHT,
    pygame.K_RETURN: Key.ENTER,
    pygame.K_KP_ENTER: Key.ENTER,
    pygame.K_ESCAPE: Key.ESCAPE,
    pygame.K_SPACE: Key.SPACE,
    pygame.K_BACKSPACE: Key.BACKSPACE,
}


def _screen_size() -> tuple[int, int] | None:
    """Return the desktop size in pixels, or None if it is unknown.

    For testing, ``PACMAN_TEST_SCREEN=1366x768`` pretends that size.
    """
    forced = os.environ.get("PACMAN_TEST_SCREEN", "")
    if forced:
        try:
            w, h = forced.lower().split("x")
            return int(w), int(h)
        except ValueError:
            pass  # bad value: use the real screen

    try:
        info = pygame.display.Info()
    except pygame.error:
        return None
    if info.current_w > 0 and info.current_h > 0:
        return int(info.current_w), int(info.current_h)
    return None


def fit_window(width: int, height: int,
               screen: tuple[int, int] | None) -> tuple[int, int]:
    """Return the window size that fits the screen.

    It never grows, keeps the proportions and leaves room for the taskbar.
    """
    if screen is None:
        return width, height
    scale = min(1.0, screen[0] * 0.95 / width, screen[1] * 0.85 / height)
    scale = max(scale, 0.3)  # never absurdly small
    return int(width * scale), int(height * scale)


class Renderer:
    """Thin drawing/input layer over pygame."""

    def __init__(self, width: int = theme.WINDOW_WIDTH,
                 height: int = theme.WINDOW_HEIGHT,
                 title: str = theme.WINDOW_TITLE) -> None:
        """Open the window.

        The canvas size is fixed; it is scaled down on smaller screens.

        Args:
            width: Design width in pixels.
            height: Design height in pixels.
            title: Window title.
        """
        pygame.init()
        self._width = width
        self._height = height
        win_w, win_h = fit_window(width, height, _screen_size())
        try:
            self._window = pygame.display.set_mode((win_w, win_h))
        except pygame.error:
            pygame.quit()
            raise
        self._canvas = pygame.Surface((width, height)).convert()
        self._surface = self._canvas  # every draw method uses this
        self._scaled = (win_w, win_h) != (width, height)
        pygame.display.set_caption(title)
        self._clock = pygame.time.Clock()
        self._fonts: dict[int, pygame.font.Font] = {}
        self._open = True

    # properties

    @property
    def width(self) -> int:
        """Window width in pixels."""
        return self._width

    @property
    def height(self) -> int:
        """Window height in pixels."""
        return self._height

    @property
    def closed(self) -> bool:
        """True once the window was closed."""
        return not self._open

    # drawing

    def clear(self, color: Color = theme.BACKGROUND) -> None:
        """Fill the whole window with one color."""
        self._surface.fill(color)

    def fill_rect(self, x: int, y: int, w: int, h: int, color: Color) -> None:
        """Draw a filled rectangle."""
        pygame.draw.rect(self._surface, color, (x, y, w, h))

    def draw_line(self, x1: int, y1: int, x2: int, y2: int,
                  color: Color, thickness: int = 1) -> None:
        """Draw a straight line."""
        pygame.draw.line(self._surface, color, (x1, y1), (x2, y2), thickness)

    def draw_rect_outline(self, x: int, y: int, w: int, h: int,
                          color: Color, thickness: int = 1) -> None:
        """Draw an empty rectangle (made of four lines)."""
        pygame.draw.rect(self._surface, color, (x, y, w, h), thickness)

    def draw_text(self, x: int, y: int, text: str,
                  color: Color = theme.TEXT_NORMAL,
                  size: int = theme.FONT_NORMAL,
                  center: bool = False) -> None:
        """Draw a line of text.

        Args:
            x: Left edge, or horizontal center if ``center`` is True.
            y: Top edge.
            text: The string to draw.
            color: Text color.
            size: Font size in pixels.
            center: Center the text horizontally on ``x``.
        """
        image = self._font(size).render(text, True, color)
        left = x - image.get_width() // 2 if center else x
        self._surface.blit(image, (left, y))

    def text_size(self, text: str,
                  size: int = theme.FONT_NORMAL) -> tuple[int, int]:
        """Return the (width, height) a text would take on screen."""
        w, h = self._font(size).size(text)
        return int(w), int(h)

    # frame / input

    def present(self) -> None:
        """Show what was drawn since the last call (scaled if needed)."""
        if self._scaled:
            pygame.transform.smoothscale(self._canvas,
                                         self._window.get_size(),
                                         self._window)
        else:
            self._window.blit(self._canvas, (0, 0))
        pygame.display.flip()

    def tick(self, fps: int = theme.FPS) -> float:
        """Limit the frame rate.

        Returns:
            Seconds elapsed since the previous call (delta time).
        """
        milliseconds = self._clock.tick(fps)
        seconds = float(milliseconds) / 1000.0
        return seconds

    def poll_events(self) -> list[KeyEvent]:
        """Collect pending key presses (and the window-close request)."""
        events: list[KeyEvent] = []
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                events.append(KeyEvent(Key.QUIT))
            elif event.type == pygame.KEYDOWN:
                mapped = _KEY_MAP.get(event.key)
                if mapped is not None:
                    events.append(KeyEvent(mapped))
                if event.unicode and event.unicode.isprintable():
                    events.append(KeyEvent(Key.CHAR, event.unicode))
        return events

    def close(self) -> None:
        """Close the window and release pygame."""
        if self._open:
            self._open = False
            pygame.quit()

    # internals

    def _font(self, size: int) -> pygame.font.Font:
        """Return a cached font of the given size."""
        if size not in self._fonts:
            self._fonts[size] = pygame.font.Font(None, size)
        return self._fonts[size]
