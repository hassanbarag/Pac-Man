# Blocking Points and Choices

The main problems and choices of the project. We solved them together.

## Cheat mode did not turn off completely

- **Problem:** pressing `C` again has to turn off cheat mode and every cheat
  that is still on.
- **Solution:** turning cheat mode off now also clears invincibility, frozen
  ghosts and the speed boost, and the player goes back to normal speed.
- **Choice:** extra lives are kept, and the score is still marked as
  `(cheated)`, because cheat mode was used in that game.
- **Where:** `toggle_cheat` in `src/logic/game/preview.py`.

## Finding the right default values

- **Problem:** the first values worked, but the game did not feel right.
- **Solution:** we changed the values and how they are used, played again and
  repeated until we were both satisfied.
- **Choice:** all of them are in one file, `src/default_values.py`, so a change
  is made in one place only.

| Value | First | Tried | Final |
|-------|-------|-------|-------|
| Player speed (cells per second) | 5 | – | 4 |
| Ghost speed when chasing | 4 | 1 | 3 |
| Ghost speed when edible | 2.5 | 0.5 | 2.5 |
| Default maze size | 28 × 31 | – | 15 × 14 |
| Largest maze side | 50 | 30 | 28 |

## Ghost behavior

- **Choice:** each ghost checks its state on every cell, so changing between
  chasing and fleeing is easy, and its path keeps adjusting to the player's
  moves.
- **No turning back:** a ghost does not go back the way it came, except in a
  dead end. It turns around once, at the moment it gets scared.
- **Overlapping:** ghosts are edible for only a few seconds, and eating all of
  them is hard if they are apart. We let them overlap, so the player can eat
  several at once.
- **Where:** `src/logic/ghosts/ghost.py` and `src/logic/ghosts/manager.py`.

## Running the game in a virtual environment

- **Choice:** we run the whole project inside a virtual environment (`.venv`),
  because it has to be portable.
- **How:** `make install` creates `.venv` and installs `requirements.txt`, and
  `make run` uses it. It works the same on another computer, without installing
  packages in the system.
- **The itch.io build:** it does not need `.venv`, because PyInstaller puts
  Python and the packages inside it.
- **Where:** `Makefile` and `requirements.txt`.
