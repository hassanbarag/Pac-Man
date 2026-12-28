# Risks

| Risk | Impact | Mitigation | Result |
|------|--------|------------|--------|
| We cannot change the assigned maze generator | If it fails or its output does not fit our game, we cannot fix it | Only `src/logic/maze/adapter.py` talks to it: it checks each maze and turns any failure into a clear error | The package is used as it is, without changes |
| Problems with `git pull` and `git merge` when both work on GitHub | Conflicts, lost work and time spent repairing files | Separate areas (logic and interface) and branches, so we rarely edit the same files | It still happened: see below |
| The same logic written twice, once in the game logic and once in the interface | Both copies can stop matching, and each change has to be made twice | Keep one copy and import it from the other part | We decided this together: the interface imports `Maze`, `Cell` and `Direction` from `src/logic/core/types.py`, and the logic imports `GameState`, `GhostView` and `HighscoreEntry` from `src/ui/protocols.py` |

## What happened with git

- The interface folder was lost on `main` on 22 December. We restored it from
  the git history.
- A merge left conflict markers in the README, which we had to clean by hand.
