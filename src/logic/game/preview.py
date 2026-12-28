from src.logic.core.types import Cell, Direction, Maze
from src.default_values import PLAYER_SPEED, SPEED_BOOST_FACTOR
from src.logic.ghosts import Ghosts
from src.logic.level import LevelGenerator
from src.parser import GameSettings
from src.logic.player import Player
from src.ui.protocols import GameState, GhostView


class LevelPreview:
    """Plays level after level: movement, eating, lives and clock.

    It satisfies ``GameView``; eating every pacgum clears the level.
    """

    def __init__(self, game: GameSettings, levels: LevelGenerator) -> None:
        """Build the first level.

        Args:
            game: The game rules (lives, effect durations).
            levels: Generator of the levels; it is consumed by this game.

        Raises:
            LevelError: A level cannot be generated.
        """
        self._levels = levels
        self._rules = game
        self._score = 0
        self._lives = game.lives
        self._state = GameState.PLAYING
        self._cheat_active = False
        self._cheat_used = False
        self._invincible = False
        self._frozen = False
        self._speed_boost = False
        self._edible_duration = float(game.edible_duration)
        self._respawn_delay = float(game.ghost_respawn_delay)
        self._level = next(self._levels)
        self._time_left = float(self._level.max_time)
        self._player, self._ghosts = self._spawn_actors()
        self._pacgums = self._level.pacgums
        self._super_pacgums = self._level.super_pacgums

    def _spawn_actors(self) -> tuple[Player, Ghosts]:
        """Place the player and the ghosts on the current level."""
        maze = self._level.maze.cells
        player = Player(self._level.player_start, maze, self._player_speed())
        ghosts = Ghosts(self._level.ghost_starts, maze,
                        self._edible_duration, self._respawn_delay)
        ghosts.frozen = self._frozen
        return player, ghosts

    def _player_speed(self) -> float:
        """Return the speed in cells per second, faster with the boost on."""
        if self._speed_boost:
            return PLAYER_SPEED * SPEED_BOOST_FACTOR
        return PLAYER_SPEED

    # -- read-only data -------------------------------------------------

    @property
    def state(self) -> GameState:
        """Current state of the game."""
        return self._state

    @property
    def score(self) -> int:
        """Current score."""
        return self._score

    @property
    def lives(self) -> int:
        """Remaining lives."""
        return self._lives

    @property
    def level(self) -> int:
        """Current level number, starting at 1."""
        return self._levels.generated

    @property
    def total_levels(self) -> int:
        """Number of levels in the game."""
        return len(self._levels)

    @property
    def time_left(self) -> float:
        """Seconds left to finish the current level."""
        return self._time_left

    @property
    def cheat_active(self) -> bool:
        """True when cheat mode is on."""
        return self._cheat_active

    @property
    def cheat_used(self) -> bool:
        """True once cheat mode was turned on during this game."""
        return self._cheat_used

    @property
    def invincible(self) -> bool:
        """True while invincibility is on."""
        return self._invincible

    @property
    def frozen(self) -> bool:
        """True while the ghosts are frozen."""
        return self._frozen

    @property
    def speed_boost(self) -> bool:
        """True while the speed boost is on."""
        return self._speed_boost

    @property
    def maze(self) -> Maze:
        """Wall bitmask grid, ``maze[y][x]``."""
        return self._level.maze.cells

    @property
    def player_pos(self) -> tuple[float, float]:
        """Player position in cell coordinates."""
        return self._player.position

    @property
    def ghosts(self) -> list[GhostView]:
        """The four ghosts."""
        return self._ghosts.views()

    @property
    def pacgums(self) -> frozenset[Cell]:
        """Cells that still hold a small pacgum."""
        return self._pacgums

    @property
    def super_pacgums(self) -> frozenset[Cell]:
        """Cells that still hold a super-pacgum."""
        return self._super_pacgums

    # -- actions --------------------------------------------------------

    def update(self, dt: float) -> None:
        """Move the characters, eat what they touch and run the clock."""
        if self._state is not GameState.PLAYING:
            return
        self._player.update(dt)
        self._ghosts.update(dt, self._player.cell)
        self._eat()
        self._meet_ghosts()
        if self._state is not GameState.PLAYING:
            return
        if not self._pacgums:            # super-pacgums are optional
            self._next_level()
            return
        self._time_left = max(0.0, self._time_left - dt)
        if self._time_left <= 0.0:
            self._state = GameState.GAME_OVER

    def _eat(self) -> None:
        """Eat and score the pacgum under the player.

        The nearest cell counts, so it is eaten from half a cell away.
        """
        x, y = self._player.position
        cell = (int(x + 0.5), int(y + 0.5))
        if cell in self._pacgums:
            self._pacgums = self._pacgums - {cell}
            self._score += self._rules.points_per_pacgum
        elif cell in self._super_pacgums:
            self._super_pacgums = self._super_pacgums - {cell}
            self._score += self._rules.points_per_super_pacgum
            self._ghosts.frighten()

    def _meet_ghosts(self) -> None:
        """Score the scared ghosts touched; any other one costs a life."""
        result = self._ghosts.collide(self._player.position)
        self._score += result.eaten * self._rules.points_per_ghost
        if result.player_hit and not self._invincible:
            self._lose_life()

    def _lose_life(self) -> None:
        """Take one life: restart the positions, or end the game.

        The eaten pacgums, the score and the clock are kept.
        """
        self._lives -= 1
        if self._lives <= 0:
            self._state = GameState.GAME_OVER
            return
        self._player.reset(self._level.player_start)
        self._ghosts.reset()

    def move(self, direction: Direction) -> None:
        """Ask the player to head in *direction*."""
        self._player.set_direction(direction)

    def pause(self) -> None:
        """Pause the game."""
        if self._state is GameState.PLAYING:
            self._state = GameState.PAUSED

    def resume(self) -> None:
        """Resume a paused game."""
        if self._state is GameState.PAUSED:
            self._state = GameState.PLAYING

    def toggle_cheat(self) -> None:
        """Turn cheat mode on or off (off also clears every cheat)."""
        self._cheat_active = not self._cheat_active
        self._cheat_used = self._cheat_used or self._cheat_active
        if not self._cheat_active:
            self._invincible = False
            self._frozen = False
            self._ghosts.frozen = False
            self._speed_boost = False
            self._player.speed = self._player_speed()

    def skip_level(self) -> None:
        """Cheat: go to the next level, or win after the last one."""
        self._next_level()

    def _next_level(self) -> None:
        """Load the next level, or win after the last one.

        Score and lives are kept; clock, pacgums and positions restart.

        Raises:
            LevelError: The next level cannot be generated.
        """
        if self._levels.generated >= len(self._levels):
            self._state = GameState.VICTORY
            return
        self._level = next(self._levels)
        self._time_left = float(self._level.max_time)
        self._player, self._ghosts = self._spawn_actors()
        self._pacgums = self._level.pacgums
        self._super_pacgums = self._level.super_pacgums

    def toggle_invincible(self) -> None:
        """Cheat: turn invincibility on or off."""
        self._invincible = not self._invincible

    def toggle_freeze(self) -> None:
        """Cheat: freeze or unfreeze the ghosts."""
        self._frozen = not self._frozen
        self._ghosts.frozen = self._frozen

    def toggle_speed(self) -> None:
        """Cheat: turn the speed boost on or off."""
        self._speed_boost = not self._speed_boost
        self._player.speed = self._player_speed()

    def add_life(self) -> None:
        """Cheat: give the player one extra life."""
        self._lives += 1
