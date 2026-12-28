Color = tuple[int, int, int]

WINDOW_WIDTH: int = 1500
WINDOW_HEIGHT: int = 1000
WINDOW_TITLE: str = "Pac-Man"
FPS: int = 60

BLACK: Color = (0, 0, 0)
BACKGROUND: Color = (20, 20, 25)
WHITE: Color = (255, 255, 255)
YELLOW: Color = (255, 255, 0)
GREY: Color = (130, 130, 140)
BLUE: Color = (60, 90, 210)
RED: Color = (230, 40, 40)
GREEN: Color = (60, 200, 90)
CYAN: Color = (90, 220, 230)
ORANGE: Color = (255, 160, 40)
PINK: Color = (255, 150, 200)
SCREEN_BG = (7, 8, 24)
PANEL_BG = (11, 13, 42)
KEY_BG = (18, 22, 58)
NEON = (47, 91, 255)
DARK = (20, 20, 24)
G_RED = (255, 42, 42)
G_PINK = (255, 122, 217)
G_CYAN = (79, 224, 232)
G_ORANGE = (255, 160, 48)
BROWN = (255, 184, 174)

TEXT_TITLE: Color = YELLOW
TEXT_NORMAL: Color = WHITE
TEXT_DIM: Color = GREY
TEXT_SELECTED: Color = YELLOW
TEXT_ERROR: Color = RED

FONT_TITLE: int = 96
FONT_BIG: int = 56
FONT_NORMAL: int = 36
FONT_SMALL: int = 24

HUD_HEIGHT: int = 40

MENU_TOP: int = 270
MENU_SPACING: int = 55
ART_SCALE: int = 4          # pixel-art size multiplier

# Game view
WALL: Color = (80, 100, 255)
WALL_BLOCK: Color = (50, 70, 190)       # the isolated '42' cells
GHOST_COLORS: list[Color] = [RED, PINK, CYAN, ORANGE]
GHOST_EDIBLE: Color = (40, 60, 200)
