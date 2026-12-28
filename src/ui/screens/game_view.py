import math

from src.ui import theme
from src.ui.screens.instructions import _circle
from src.ui.pixel_art import (ART_SIZE, GHOST, HEART, PACMAN_CLOSED,
                              PACMAN_OPEN, draw_art, oriented)
from src.ui.protocols import (Direction, GameState, GameView, GhostView,
                              WALL_ALL)
from src.ui.renderer import Key, KeyEvent, Renderer
from src.ui.screens.base import Action, Screen

MOVES: dict[Key, Direction] = {
    Key.UP: Direction.UP, Key.DOWN: Direction.DOWN,
    Key.LEFT: Direction.LEFT, Key.RIGHT: Direction.RIGHT,
}
MOUTH_PERIOD = 0.12     # seconds between mouth open/close
LOW_TIME = 10           # the timer turns red under this many seconds
BLINK_PERIOD = 0.10     # seconds a super-pacgum stays on, then off
MAX_HEARTS = 5          # more lives than this are shown as "heart x N"
HEART_SCALE = 2         # screen pixels per heart pixel
HEART_GAP = 6           # space between two hearts
LIVES_INDEX = 1         # position of "Lives" in the HUD row


def compute_layout(cols: int, rows: int, width: int,
                   height: int) -> tuple[int, int, int]:
    """Find the cell size that makes the maze fit above the HUD."""
    if cols <= 0 or rows <= 0:
        return 1, 0, 0
    area_h = height - theme.HUD_HEIGHT
    cell = max(1, min(width // cols, area_h // rows))
    return cell, (width - cell * cols) // 2, (area_h - cell * rows) // 2


def format_time(seconds: float) -> str:
    """Return the remaining time as whole seconds (rounded up)."""
    return str(max(0, math.ceil(seconds)))


def sprite_scale(cell: int) -> int:
    """Return how many screen pixels one sprite pixel covers in a cell."""
    return max(1, (cell * 4 // 5) // ART_SIZE)


def cheat_label(game: GameView) -> str:
    """Return the HUD text that shows which cheats are on."""
    tags: list[str] = []
    if game.invincible:
        tags.append("INV")
    if game.frozen:
        tags.append("FRZ")
    if game.speed_boost:
        tags.append("SPD")
    return " ".join(["CHEAT", *tags])


class GameViewScreen(Screen):
    """Draws a running game and forwards the player's keys to it."""

    def __init__(self, game: GameView) -> None:
        """Create the view.

        Args:
            game: Anything that satisfies the ``GameView`` protocol.
        """
        self._game = game
        self._facing = Direction.RIGHT
        self._last_pos = game.player_pos
        self._time = 0.0

    @property
    def game(self) -> GameView:
        """The game being displayed."""
        return self._game

    @property
    def facing(self) -> Direction:
        """The direction Pac-Man is drawn facing."""
        return self._facing

    def handle_key(self, event: KeyEvent) -> Action | None:
        """Move with arrows/WASD, pause with P or ESC, toggle cheats with C.

        Cheats: N next level, I invincible, F freeze, L life, V speed.
        """
        if event.key is Key.QUIT:
            return Action.EXIT
        if event.key in MOVES:
            self._game.move(MOVES[event.key])
        elif event.key is Key.ESCAPE:
            return Action.PAUSE
        elif event.key is Key.CHAR:
            return self._handle_char(event.char.lower())
        return None

    def update(self, dt: float) -> Action | None:
        """Advance the game and report when it ends."""
        self._time += dt
        if self._game.state is GameState.PLAYING:
            self._game.update(dt)
        self._track_facing()
        state = self._game.state
        if state is GameState.GAME_OVER:
            return Action.GAME_OVER
        if state is GameState.VICTORY:
            return Action.VICTORY
        return None

    def draw(self, renderer: Renderer) -> None:
        """Draw the maze, the items, the characters and the HUD."""
        maze = self._game.maze
        rows = len(maze)
        cols = len(maze[0]) if rows else 0
        cell, ox, oy = compute_layout(cols, rows, renderer.width,
                                      renderer.height)
        self._draw_maze(renderer, cell, ox, oy)
        self._draw_items(renderer, cell, ox, oy)
        for ghost in self._game.ghosts:
            self._draw_ghost(renderer, ghost, cell, ox, oy)
        self._draw_player(renderer, cell, ox, oy)
        self._draw_hud(renderer)

    def _handle_char(self, char: str) -> Action | None:
        """Handle a typed character (pause and cheat keys)."""
        if char == "p":
            return Action.PAUSE
        if char == "c":
            self._game.toggle_cheat()
        elif self._game.cheat_active:
            self._handle_cheat(char)
        return None

    def _handle_cheat(self, char: str) -> None:
        """Run one cheat key (only called while cheat mode is on)."""
        game = self._game
        if char == "n":
            game.skip_level()
        elif char == "i":
            game.toggle_invincible()
        elif char == "f":
            game.toggle_freeze()
        elif char == "l":
            game.add_life()
        elif char == "v":
            game.toggle_speed()

    def _track_facing(self) -> None:
        """Remember which way the player last moved."""
        x, y = self._game.player_pos
        dx, dy = x - self._last_pos[0], y - self._last_pos[1]
        if abs(dx) > abs(dy):
            self._facing = Direction.RIGHT if dx > 0 else Direction.LEFT
        elif dy != 0:
            self._facing = Direction.DOWN if dy > 0 else Direction.UP
        self._last_pos = (x, y)

    def _wall_segments(self, cell: int, ox: int,
                       oy: int) -> list[tuple[int, int, int, int]]:
        """List every wall once, as ``(x1, y1, x2, y2)`` screen lines.

        Walls between two '42' cells are left out, for one clean shape.

        Args:
            cell: Cell size in pixels.
            ox: Left edge of the maze on screen.
            oy: Top edge of the maze on screen.

        Returns:
            Horizontal and vertical wall lines.
        """
        maze = self._game.maze
        rows = len(maze)
        cols = len(maze[0]) if rows else 0
        north = Direction.UP.wall_bit
        east = Direction.RIGHT.wall_bit
        south = Direction.DOWN.wall_bit
        west = Direction.LEFT.wall_bit
        segments: list[tuple[int, int, int, int]] = []
        for y, row in enumerate(maze):
            for x, value in enumerate(row):
                left, top = ox + x * cell, oy + y * cell
                solid = value & 15 == WALL_ALL
                if value & north and not (
                        solid and y > 0 and maze[y - 1][x] & 15 == WALL_ALL):
                    segments.append((left, top, left + cell, top))
                if value & west and not (
                        solid and x > 0 and maze[y][x - 1] & 15 == WALL_ALL):
                    segments.append((left, top, left, top + cell))
                if value & south and (y == rows - 1
                                      or not maze[y + 1][x] & north):
                    segments.append((left, top + cell, left + cell,
                                     top + cell))
                if value & east and (x == cols - 1
                                     or not maze[y][x + 1] & west):
                    segments.append((left + cell, top, left + cell,
                                     top + cell))
        return segments

    @staticmethod
    def _bar(renderer: Renderer, seg: tuple[int, int, int, int],
             thick: int, extend: int, color: theme.Color) -> None:
        """Draw one wall line as a filled bar of the given thickness."""
        x1, y1, x2, y2 = seg
        half = thick // 2
        if y1 == y2:  # Horizontal
            renderer.fill_rect(min(x1, x2) - extend, y1 - half,
                               abs(x2 - x1) + 2 * extend, thick, color)
        else:  # vertical
            renderer.fill_rect(x1 - half, min(y1, y2) - extend,
                               thick, abs(y2 - y1) + 2 * extend, color)

    def _draw_maze(self, renderer: Renderer, cell: int, ox: int,
                   oy: int) -> None:
        """Draw the walls as blue tubes with a dark center (Pac-Man style)."""
        thick = max(11, cell // 10)
        inner = max(2, thick // 3)
        segments = self._wall_segments(cell, ox, oy)
        for seg in segments:
            self._bar(renderer, seg, thick, thick // 2, theme.WALL)
        for seg in segments:
            self._bar(renderer, seg, inner, 0, theme.BACKGROUND)

    def _draw_items(self, renderer: Renderer, cell: int, ox: int,
                    oy: int) -> None:
        """Draw pacgums (small dots) and blinking super-pacgums."""
        small = max(10, cell // 8)
        big = max(24, cell // 3)
        for x, y in self._game.pacgums:
            renderer.fill_rect(ox + x * cell + (cell - small) // 2,
                               oy + y * cell + (cell - small) // 2,
                               small, small, theme.BROWN)
        if int(self._time / BLINK_PERIOD) % 2 != 0:
            return  # blink: super-pacgums are hidden this half-period
        for x, y in self._game.super_pacgums:
            _circle(renderer, ox + x * cell + cell // 2,
                    oy + y * cell + cell // 2, big // 2, theme.BROWN)

    def _sprite_origin(self, x: float, y: float, cell: int, ox: int,
                       oy: int, scale: int) -> tuple[int, int]:
        """Return the top-left pixel that centers a sprite on cell (x, y)."""
        size = ART_SIZE * scale
        return (ox + int(x * cell) + (cell - size) // 2,
                oy + int(y * cell) + (cell - size) // 2)

    def _draw_player(self, renderer: Renderer, cell: int, ox: int,
                     oy: int) -> None:
        """Draw Pac-Man facing his direction, with a moving mouth."""
        scale = sprite_scale(cell)
        x, y = self._game.player_pos
        px, py = self._sprite_origin(x, y, cell, ox, oy, scale)
        mouth_open = int(self._time / MOUTH_PERIOD) % 2 == 0
        art = PACMAN_OPEN if mouth_open else PACMAN_CLOSED
        draw_art(renderer, px, py, oriented(art, self._facing),
                 {"Y": theme.YELLOW}, scale)

    def _draw_ghost(self, renderer: Renderer, ghost: GhostView, cell: int,
                    ox: int, oy: int) -> None:
        """Draw a ghost: normal, scared (edible) or just eyes (eaten)."""
        scale = sprite_scale(cell)
        gx, gy = self._sprite_origin(ghost.x, ghost.y, cell, ox, oy, scale)
        eyes = {"W": theme.WHITE, "B": theme.BLUE}
        if ghost.eaten:
            palette = eyes
        elif ghost.edible:
            palette = {"R": theme.GHOST_EDIBLE, "W": theme.WHITE,
                       "B": theme.WHITE}
        else:
            color = theme.GHOST_COLORS[ghost.index % len(theme.GHOST_COLORS)]
            palette = {"R": color, **eyes}
        draw_art(renderer, gx, gy, GHOST, palette, scale)

    def _draw_hud(self, renderer: Renderer) -> None:
        """Draw score, lives, level and time along the bottom."""
        game = self._game
        top = renderer.height - theme.HUD_HEIGHT
        renderer.fill_rect(0, top, renderer.width, theme.HUD_HEIGHT,
                           theme.BLACK)
        renderer.draw_line(0, top, renderer.width, top, theme.GREY, 1)
        time_color = (theme.TEXT_ERROR if game.time_left <= LOW_TIME
                      else theme.TEXT_NORMAL)
        dots_left = len(game.pacgums)
        items = [
            (f"Score: {game.score}", theme.TEXT_NORMAL),
            ("", theme.TEXT_NORMAL),  # lives: drawn with icons below
            (f"Level: {game.level}/{game.total_levels}", theme.TEXT_NORMAL),
            (f"Pacgums: {dots_left}", theme.TEXT_NORMAL),
            (f"Time: {format_time(game.time_left)}", time_color),
        ]
        if game.cheat_active:
            items.append((cheat_label(game), theme.ORANGE))
        for i, (text, color) in enumerate(items):
            cx = renderer.width * (2 * i + 1) // (2 * len(items))
            if i == LIVES_INDEX:
                self._draw_lives(renderer, cx, top, game.lives)
            else:
                renderer.draw_text(cx, top + 11, text, color,
                                   theme.FONT_SMALL + 4, center=True)

    def _draw_lives(self, renderer: Renderer, cx: int, top: int,
                    lives: int) -> None:
        """Draw 'Lives:' followed by hearts (or one heart and 'x N').

        Args:
            renderer: Where to draw.
            cx: Horizontal center of this HUD slot.
            top: Top edge of the HUD bar.
            lives: Remaining lives.
        """
        size = theme.FONT_SMALL + 4
        label_w, _label_h = renderer.text_size("Lives:", size)
        heart_w = len(HEART[0]) * HEART_SCALE
        heart_h = len(HEART) * HEART_SCALE
        if lives <= MAX_HEARTS:
            count, suffix = max(0, lives), ""
        else:
            count, suffix = 1, f"x{lives}"
        suffix_w = renderer.text_size(suffix, size)[0] if suffix else 0
        hearts_w = count * heart_w + max(0, count - 1) * HEART_GAP
        total = label_w + 10 + hearts_w
        if suffix:
            total += 10 + suffix_w
        x = cx - total // 2
        renderer.draw_text(x, top + 11, "Lives:", theme.TEXT_NORMAL, size)
        x += label_w + 10
        y = top + (theme.HUD_HEIGHT - heart_h) // 2
        for _ in range(count):
            draw_art(renderer, x, y, HEART, {"R": theme.RED}, HEART_SCALE)
            x += heart_w + HEART_GAP
        if suffix:
            renderer.draw_text(x + 4, top + 11, suffix, theme.TEXT_NORMAL,
                               size)
