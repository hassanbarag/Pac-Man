# Acceptance Tests

We checked the game with automatic unit tests (`unittest`) during development.
The test files are not part of the submission; this page sums up what they
covered.

**Last full run:** 23 December 2026, 101 tests, all passed.

## Features tested

| Area | Tests | What must happen |
|------|-------|------------------|
| Configuration | 20 | A missing file, broken JSON or missing keys give a warning and the default values; there are always at least 10 levels |
| Maze | 10 | The maze comes from the assigned package; the same seed gives the same maze; every open cell can be reached; a package failure becomes a clear error |
| Levels | 22 | The number of pacgums follows the configuration; none is inside a wall; eating all of them loads the next level, and the last level wins the game |
| Player | 16 | The keys move the player; walls stop it; a turn is remembered until it is possible |
| Ghosts | 19 | They chase the player, flee when edible, and return to the game some time after being eaten |
| Score and lives | 11 | Each item gives the configured points once; a ghost takes one life; losing the last life ends the game |
| Speed cheat | 3 | The player moves twice as fast, and goes back to normal speed when it is off |

These tests did not cover the highscores, the look of the screens or the
itch.io package.

## Bugs found and fixed

| Bug | Fix |
|-----|-----|
| Only the first missing key of the configuration was reported | One warning now lists all of them |
| The speed cheat did not work correctly | The player speed is now doubled while it is on |
| Turning cheat mode off left some cheats on | It now clears invincibility, frozen ghosts and the speed boost |
| A missing Python package showed a traceback | The game now says which one is missing and asks to run `make install` |
| Asking whether the window was closed also closed it | The check now only reads the state |
