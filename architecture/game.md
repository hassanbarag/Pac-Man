---
name: Core game
description: Game loop, levels and mazes, player, ghosts, scoring and cheats
---

`LevelPreview` is the running game: it builds each level and updates the
player and the ghosts.

- **Score:** pacgums, super-pacgums and scared ghosts add the `points_per_*`
  values of the configuration.
- **Lives:** any other ghost takes a life and restarts the positions; the game
  is over at zero lives or when the level time runs out.
- **Levels:** eating every pacgum loads the next level, with victory after the
  last one. Super-pacgums are not needed.
- **Cheats:** invincibility, frozen ghosts, speed boost, extra life and level
  skip.

Speeds and collision distance live in `src/default_values.py`.

```mermaid
flowchart TD
    Loop[Game: score, lives, levels, cheats] --> LevelGen[Level generator]
    LevelGen --> Level[Level model]
    LevelGen --> Maze[Maze adapter]
    Loop --> Player[Player movement]
    Loop --> Ghosts[Ghosts]
    Ghosts --> Algorithm[Ghost algorithm]
    Ghosts --> Pathing[Shortest paths]

    click Loop call navigate("../src/logic/game/preview.py")
    click LevelGen call navigate("../src/logic/level/generator.py")
    click Level call navigate("../src/logic/level/model.py")
    click Maze call navigate("../src/logic/maze/adapter.py")
    click Player call navigate("../src/logic/player/movement.py")
    click Ghosts call navigate("../src/logic/ghosts/manager.py")
    click Algorithm call navigate("../src/logic/ghosts/ghost.py")
    click Pathing call navigate("../src/logic/ghosts/pathing.py")
```

## Source

- `../src/logic/game/preview.py` — `LevelPreview`, the game that implements
  `GameView`; it takes `GameSettings` and a `LevelGenerator` and handles
  score, lives, time, level changes and cheats
- `../src/logic/level/generator.py` — creates the levels from their specs, one
  per `next()`
- `../src/logic/level/model.py` — `build_level`: super-pacgums in the corners,
  `pacgum` pacgums at random over the free cells, start cells and time limit
  of a level
- `../src/logic/maze/adapter.py` — `generate_maze`: calls the assigned
  A-Maze-ing package, without changing it, and checks the result
- `../src/logic/player/movement.py` — grid movement, buffered turns, wall checks
- `../src/logic/ghosts/manager.py` — the four ghosts: update, scare, collisions
- `../src/logic/ghosts/ghost.py` — the ghost algorithm: where to go in each
  cell, and the chase, flee, eaten and respawn modes
- `../src/logic/ghosts/pathing.py` — `distance_map`: steps from the player to
  every cell, used to chase and flee
