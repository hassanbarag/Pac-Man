# -- limits accepted in the configuration ----------------------------------
MIN_SIDE, MAX_SIDE = 5, 28          # maze width and height, in cells
MIN_TIME, MAX_TIME = 10, 3600        # seconds allowed per level
MIN_LIVES, MAX_LIVES = 1, 99
MIN_EFFECT_TIME, MAX_EFFECT_TIME = 1, 60   # edible duration, respawn delay
MAX_POINTS = 1_000_000
MAX_SEED = 2**32 - 1
MAX_LEVELS = 100

# -- used when the configuration does not set the value --------------------
DEFAULT_HIGHSCORE_FILENAME = "highscores.json"
DEFAULT_WIDTH = 15
DEFAULT_HEIGHT = 14
DEFAULT_LIVES = 3
DEFAULT_PACGUM = 42
DEFAULT_POINTS_PER_PACGUM = 10
DEFAULT_POINTS_PER_SUPER_PACGUM = 50
DEFAULT_POINTS_PER_GHOST = 200
DEFAULT_SEED = 42                    # fixed seed of level 1
DEFAULT_LEVEL_MAX_TIME = 90
DEFAULT_EDIBLE_DURATION = 7          # seconds ghosts stay edible
DEFAULT_GHOST_RESPAWN_DELAY = 5      # seconds before an eaten ghost returns

# -- levels ----------------------------------------------------------------
# ``levels`` is an optional list; missing levels, and the missing width,
# height, seed or time of a level, are filled in by ``resolve_levels``.
MIN_LEVELS = 10                      # the subject asks for at least ten
RANDOM_SEED = 0                      # seed 0 asks for a random maze

# -- movement (not configurable) -------------------------------------------
PLAYER_SPEED = 4.0                   # cells per second
CHASE_SPEED = 3.0                    # ghosts: a bit slower than the player
EDIBLE_SPEED = 2.5                   # scared ghosts are slow
SPEED_BOOST_FACTOR = 2               # cheat: the player moves this much faster
COLLISION_DISTANCE = 0.6             # cells between centres that touch

# -- maze shape ------------------------------------------------------------
PERFECT_MAZE = False                 # False keeps the loops Pac-Man needs
