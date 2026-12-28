from src.ui.protocols import Direction
from src.ui.renderer import Renderer
from src.ui.theme import Color

Art = list[str]

PACMAN_OPEN: Art = [
    "...YYYYY...",
    "..YYYYYYY..",
    ".YYYYYYYY..",
    ".YYYYYYY...",
    "YYYYYYY....",
    "YYYYYY.....",
    "YYYYYYY....",
    ".YYYYYYY...",
    ".YYYYYYYY..",
    "..YYYYYYY..",
    "...YYYYY...",
]

PACMAN_CLOSED: Art = [
    "...YYYYY...",
    ".YYYYYYYYY.",
    "YYYYYYYYYYY",
    "YYYYYYYYYYY",
    "YYYYYYYYYYY",
    "YYYYYYYYYYY",
    "YYYYYYYYYYY",
    "YYYYYYYYYYY",
    "YYYYYYYYYYY",
    ".YYYYYYYYY.",
    "...YYYYY...",
]

GHOST: Art = [
    "...RRRRR...",
    ".RRRRRRRRR.",
    "RRRRRRRRRRR",
    "RRWWRRRWWRR",
    "RRWBRRRWBRR",
    "RRRRRRRRRRR",
    "RRRRRRRRRRR",
    "RRRRRRRRRRR",
    "RRRRRRRRRRR",
    "RRRRRRRRRRR",
    "RR.RRRRR.RR",
]

HEART: Art = [
    ".RR...RR.",
    "RRRR.RRRR",
    "RRRRRRRRR",
    "RRRRRRRRR",
    ".RRRRRRR.",
    "..RRRRR..",
    "...RRR...",
    "....R....",
]

ART_SIZE = 11  # every sprite is 11 x 11 pixels


def oriented(art: Art, direction: Direction) -> Art:
    """Return a sprite that faces ``direction`` (drawn facing RIGHT).

    Args:
        art: A sprite that faces right.
        direction: The direction it should face.

    Returns:
        The same sprite, mirrored or rotated.
    """
    if direction is Direction.RIGHT:
        return art
    if direction is Direction.LEFT:
        return [row[::-1] for row in art]
    transposed = ["".join(column) for column in zip(*art)]
    if direction is Direction.DOWN:
        return transposed
    return transposed[::-1]  # UP


def draw_art(renderer: Renderer, x: int, y: int, art: Art,
             palette: dict[str, Color], scale: int = 4) -> None:
    """Draw a sprite.

    Args:
        renderer: Where to draw.
        x: Left edge on screen.
        y: Top edge on screen.
        art: The sprite rows.
        palette: Maps a character (e.g. ``"Y"``) to a color.
        scale: How many screen pixels one sprite pixel covers.
    """
    for row_index, line in enumerate(art):
        for col_index, char in enumerate(line):
            color = palette.get(char)
            if color is not None:
                renderer.fill_rect(x + col_index * scale,
                                   y + row_index * scale,
                                   scale, scale, color)
