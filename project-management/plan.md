---
name: Plan
description: Step-by-step construction plan derived from the subject (v1.5)
---

# Construction plan

Created: 2026-12-13 · Source: `en.subject.pdf` v1.5

A step is **done** only when its *Verification* passes and `make lint` is
green.

## Dependency graph

```mermaid
flowchart LR
    S0[0 Base] --> S1[1 Config]
    S0 --> S2[2 Maze adapter]
    S0 --> S9[9 Highscores]
    S2 --> S3[3 Level model]
    S3 --> S4[4 Player]
    S3 --> S5[5 Ghosts]
    S1 --> S6[6 Game core]
    S4 --> S6
    S5 --> S6
    S6 --> S7[7 Cheats]
    S6 --> S8[8 Game screens]
    S9 --> S8
    S8 --> S10[10 MLX audit]
    S8 --> S11[11 Packaging]
    S11 --> S13[13 Defense rehearsal]
    S12[12 README + PM docs] --> S13
```

Critical path: 0 → 2 → 3 → 4/5 → 6 → 8 → 11 → 13.
Parallel: 1 ∥ 2, 4 ∥ 5, 9 and 12 at any time.

## Steps

### 0 · Base hygiene
- `.gitignore` at the root (caches, venv, build/dist, editors).
- Makefile with `install`, `run`, `debug`, `clean` and `lint`.
- Add the assigned wheel to `requirements.txt`.
- Remove our own `mazegenerator.py` and `maze.py` (subject: *you must not
  write your own generator*).
- **Verification:** `make install && make lint` passes; `git status` shows no
  caches.

### 1 · Robust config (`src/parser`)
- Keys: global defaults + `levels` list of per-level values.
- The game always has at least 10 levels. The ones in `levels` keep their
  values; the missing ones use the defaults (level 1 has a fixed seed, the rest
  are random).
- Validate each value (type and limits); a wrong one is replaced by its default
  with a warning.
- Keys for the edible duration and the ghost respawn delay.
- Unknown keys are ignored; never a traceback.
- **Verification:**
  - Missing file, broken JSON, `"lives": -5`, unknown key, 0 or 2 arguments →
    clear message; the game continues with defaults or exits cleanly.
  - `config.json` with 3 levels → the game has 10 levels, and levels 1–3 use
    the values of the file.

### 2 · Maze adapter (`src/logic/maze`)
- Use the wheel as it is, with `perfect=False`; fixed seed for level 1, random
  for the others.
- Catch the errors of the generator → clean message.
- Expose the walls of each cell, the center cell and the 4 corners.
- **Verification:** same seed ⇒ same grid; forced failure ⇒ message, no
  traceback; wheel files untouched.

### 3 · Level model (`src/logic/level`)
- Pacgums in the corridors, super-pacgums in the 4 corners, player at the
  center, ghosts in the corners.
- **Verification:** unit test of the positions; no pacgum inside walls.

### 4 · Player (`src/logic/player`)
- Movement on the grid, arrows + WASD, wall collision, remembered turn.
- **Verification:** the player never passes through a wall.

### 5 · Ghosts (`src/logic/ghosts`)
- States: chase, edible, and eaten → back in its own corner after some seconds.
- **Verification:** tests of the change from one state to another.

### 6 · Game core (`src/logic/game`)
- Score, lives, respawn at the center, level win, time limit, pause, game over
  and victory.
- **Verification:** the score never decreases; losing the last life ⇒ game
  over; all pacgums eaten ⇒ next level; lives and score kept between levels.

### 7 · Cheat mode
- Invincibility, level skip, ghost freeze, extra lives and speed; shown in the
  HUD.
- **Verification:** a reviewer reaches the victory screen in less than 2
  minutes.

### 8 · Game screens (`src/ui`)
- Game view + HUD (score, lives, level, time), pause menu, game over and
  victory with name entry; full loop in `src/ui/app.py`.
- **Verification:** manual run Menu → Game → Name → Menu, no crash.

### 9 · Highscores (`src/logic/highscores_save.py`)
- Name of 10 characters at most (letters, digits and spaces); score ≥ 0; top
  10; safe with a missing or corrupt file.
- **Verification:** check an empty file, garbage, 11 entries and invalid names.

### 10 · MLX-equivalence audit
- List each pygame function used and its MLX equivalent; replace the ones
  without one.
- **Verification:** the table is in `project-management/`.

### 11 · Packaging
- PyInstaller spec at the root, `make build`, instructions inside the package,
  unlisted itch.io build.
- **Verification:** download it from itch.io on a clean machine → playable.

### 12 · README + project management
- README in English with all the mandatory sections (subject ch. IX).
- Timeline, risks, team organization, acceptance tests and blocking points.
- **Verification:** every section exists and every link opens.

### 13 · Defense rehearsal
- Edit the configuration live, reinstall the wheel, build the package again and
  run `make lint`.
