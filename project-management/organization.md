---
name: Organization
description: Team organization and responsibilities for the Pac-Man project
---

# Team Organization

## Who did what

| Member | Area | Work |
|--------|------|------|
| Stefan | Game logic | Configuration parser, documentation, player and ghosts |
| Hassan | Graphics / UI | First UI example, UI with static data, refined screens |
| Both | Integration | Joining the parts, fixing errors, refining the game |

## How we worked

- **Weeks 1 to 3:** each of us worked on a separate area. The UI used static
  data, so it did not have to wait for the game logic.
- **Week 4:** we worked together to join both parts.

## How we made decisions

We made the decisions about the final game together: we changed something,
played, and repeated until we were both satisfied. The default values are the
clearest example.

## How we handled issues

We fixed the integration errors together and tested the game again after each
change. The main ones, such as turning cheat mode off completely, are in
[blocking-points.md](blocking-points.md).

## Project areas

```mermaid
flowchart TB
    PM["Project management<br/>Timeline · Organization<br/>Blocking points"]

    subgraph DEV["Development"]
        CFG["Configuration<br/>JSON + comments<br/>Defaults, validation and errors"]
        MAZE["Maze integration<br/>Assigned A-Maze-ing package<br/>Adapter · PERFECT=False"]
        CORE["Game core<br/>Game loop · States · Player<br/>Ghosts · Score · Levels"]
        UI["Graphical interface<br/>Menu · HUD · Pause<br/>Game Over · Victory"]
        HS["Highscores<br/>Top 10 · Persistence<br/>Validation · Name entry"]
        CHEAT["Cheat mode<br/>Invincibility · Level skip<br/>Freeze ghosts · Extras"]
    end

    PM --> DEV
    CFG --> CORE
    MAZE --> CORE
    HS --> CORE
    CORE --> UI
    HS --> UI
    CHEAT --> CORE

    click PM call navigate("./timeline.md")
    click CFG call navigate("../architecture/configuration.md")
    click MAZE call navigate("../architecture/game.md")
    click CORE call navigate("../architecture/game.md")
    click UI call navigate("../architecture/interface.md")
    click HS call navigate("../src/logic/highscores_save.py")
    click CHEAT call navigate("../src/logic/game/preview.py")
```

## Source

- `./timeline.md` — work done each week
- `../architecture/configuration.md` — configuration
- `../architecture/game.md` — game core and maze
- `../architecture/interface.md` — interface and persistence
- `../src/logic/highscores_save.py` — highscore storage
- `../src/logic/game/preview.py` — cheat effects
