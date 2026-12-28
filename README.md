# Pac-Man

A classic arcade game remake built with **Python** and **Pygame**, featuring procedural maze generation and a modular object-oriented architecture.

Collect pacgums, avoid four chasing ghosts, use power-ups and complete every level before time runs out.

<p align="center">
  <img src="assets/gameplay.png" alt="Pac-Man gameplay" width="49%">
  <img src="assets/main-menu.png" alt="Pac-Man main menu" width="49%" height="490">
</p>

## ✨ Features

- 10+ levels with procedurally generated mazes using the A-Maze-ing `mazegenerator` package.
- Four ghosts with pathfinding-based AI using Breadth-First Search (BFS).
- Super-pacgums that make ghosts edible for a limited time.
- Persistent top-10 highscore system.
- Configurable gameplay through a JSON configuration file.
- Complete UI: main menu, instructions, highscores, pause, game-over and victory screens.
- Cheat mode with invincibility, frozen ghosts, speed boost, extra lives and level skip.
- Robust error handling for configuration, maze generation and highscore storage.

---

## 🚀 Quick Start

Install dependencies and launch the game:

```bash
make
```

Or run the commands separately:

```bash
make install
make run
```

The game starts with the default `config.json` configuration.

To use a custom configuration:

```bash
source .venv/bin/activate
python3 pac-man.py my_config.json
```

---

## 🎮 Controls

| Key | Action |
|---|---|
| Arrow keys / WASD | Move Pac-Man |
| P / ESC | Pause |
| C | Toggle cheat mode |
| I | Invincibility (cheat) |
| F | Freeze ghosts (cheat) |
| L | Extra life (cheat) |
| V | Speed boost (cheat) |
| N | Skip level (cheat) |

---

## ⚙️ Configuration

The game uses `config.json` to configure gameplay settings, scoring and level generation. JSON files support `#`, `//` and `/* */` comments.

Example:

```jsonc
{
  "highscore_filename": "highscores.json",
  "lives": 3,
  "pacgum": 42,
  "points_per_pacgum": 10,
  "points_per_super_pacgum": 50,
  "points_per_ghost": 200,
  "seed": 42,
  "level_max_time": 90,
  "edible_duration": 7,
  "ghost_respawn_delay": 5,
  "levels": [
    { "width": 15, "height": 14 },
    { "width": 16, "height": 15, "level_max_time": 120 },
    { "width": 20, "height": 19, "seed": 7 }
  ]
}
```

Level-specific settings can override the default maze dimensions, time limit and generation seed.

Missing or invalid values are handled with safe defaults and warnings. The game always provides at least 10 levels.

---

## 🏗️ Architecture

The project separates configuration, game logic and user interface into independent modules.

```text
pac-man/
└── src/
    ├── parser/          # Configuration loading and validation
    ├── logic/
    │   ├── core/        # Shared game types and structures
    │   ├── maze/        # Maze generation adapter
    │   ├── level/       # Level construction and generation
    │   ├── player/      # Player movement
    │   ├── ghosts/      # Ghost behavior and pathfinding
    │   ├── game/        # Game rules, state and progression
    │   └── highscores_save.py
    ├── ui/              # Screens, rendering and input
    ├── default_values.py
    └── packaged.py
```

---

## 🛠️ Makefile Commands

| Command | Description |
|---|---|
| `make` | Install dependencies and launch the game |
| `make install` | Create the virtual environment and install dependencies |
| `make run` | Launch the game with `config.json` |
| `make debug` | Run with the Python debugger (`pdb`) |
| `make lint` | Run Flake8 and Mypy checks |
| `make lint-strict` | Run strict Mypy checks |
| `make build` | Build the distributable application |
| `make clean` | Remove caches, build artifacts and virtual environment |

---

## 📦 Build

Create a standalone Linux distribution using PyInstaller:

```bash
make build
```

The build produces a standalone application folder and a Linux ZIP archive in `dist/`, ready for distribution.
