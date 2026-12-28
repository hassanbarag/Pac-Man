---
name: Pac-Man
description: Overview of the main subsystems of the Pac-Man game
---

Pac-Man is divided into three main subsystems. Each one links to its detail
diagram, and from there you reach the code that implements it.

```mermaid
flowchart TD
    Entry[pac-man.py] --> Config[Configuration]
    Entry --> Game[Game]
    Entry --> UI[Interface]
    Entry --> Packaged[Start of the packaged game]

    click Entry call navigate("./pac-man.py")
    click Config call navigate("./architecture/configuration.md")
    click Game call navigate("./architecture/game.md")
    click UI call navigate("./architecture/interface.md")
    click Packaged call navigate("./src/packaged.py")
```

## Source

- `./pac-man.py` — game entry point
- `./architecture/configuration.md` — configuration detail
- `./architecture/game.md` — core game, levels, maze and ghost algorithm detail
- `./architecture/interface.md` — interface and persistence detail
- `./src/packaged.py` — lets the itch.io build start with a double click

## Documentation

- [README](./README.md) — project presentation and how to use this map
