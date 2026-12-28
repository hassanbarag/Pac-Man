---
name: Interface and persistence
description: Screen loop, drawing layer, game view with HUD and the highscore system
---

The app owns the screens and runs the loop. It only talks to the game through
the `GameView` protocol, so it can show any game that implements it. Each
screen returns an `Action` and the app decides which screen comes next.
Highscores are saved to a JSON file.

```mermaid
flowchart TD
    App[App: screen loop] --> Protocols[Protocols]
    App --> Renderer[Renderer]
    App --> Base[Screen base and actions]
    Base --> MainMenu[Main Menu]
    Base --> View[Game view]
    Base --> Pause[Pause menu]
    Base --> End[Game over and victory]
    Base --> HS[Highscores]
    Base --> Instructions[Instructions]
    Storage[Highscore storage] --> Protocols
    View --> Art[Pixel art]
    MainMenu --> Art
    Art --> Renderer
    Renderer --> Theme[Theme]

    click App call navigate("../src/ui/app.py")
    click Protocols call navigate("../src/ui/protocols.py")
    click Renderer call navigate("../src/ui/renderer.py")
    click Base call navigate("../src/ui/screens/base.py")
    click MainMenu call navigate("../src/ui/screens/main_menu.py")
    click View call navigate("../src/ui/screens/game_view.py")
    click Pause call navigate("../src/ui/screens/pause.py")
    click End call navigate("../src/ui/screens/end_screen.py")
    click HS call navigate("../src/ui/screens/highscores.py")
    click Instructions call navigate("../src/ui/screens/instructions.py")
    click Storage call navigate("../src/logic/highscores_save.py")
    click Theme call navigate("../src/ui/theme.py")
    click Art call navigate("../src/ui/pixel_art.py")
```

## Source

- `../src/ui/app.py` — active screen, main loop, error handling
- `../src/ui/protocols.py` — what the UI expects from the game (`GameView`)
  and from the highscores (`HighscoreStore`)
- `../src/ui/renderer.py` — thin pygame layer: drawing and key events
- `../src/ui/screens/base.py` — `Screen`, the base class of every screen, and
  `Action`, what a screen asks the app to do
- `../src/ui/screens/main_menu.py` — menu buttons and preview of the best
  scores
- `../src/ui/screens/game_view.py` — maze, characters, HUD and cheat keys
- `../src/ui/screens/pause.py` — resume the game or return to the main menu
- `../src/ui/screens/end_screen.py` — final score and name entry
- `../src/ui/screens/highscores.py` — top 10 table
- `../src/ui/screens/instructions.py` — how to play and controls
- `../src/logic/highscores_save.py` — `JsonHighscores`: loads and saves the top 10
  as JSON (implements `HighscoreStore`)
- `../src/ui/theme.py` — colors, sizes and fonts
- `../src/ui/pixel_art.py` — sprites and how they are drawn
