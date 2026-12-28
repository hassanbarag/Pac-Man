---
name: Configuration
description: Loading the JSON config, default values and the settings of each level
---

The loader reads `config.json` and validates every key. A missing or invalid
value is replaced by its default. The result is a `Config` with the game rules
and the settings of at least ten levels.

```mermaid
flowchart LR
    Arguments[Command line argument] --> Loader[Config loader]
    Loader --> Config[Config]
    Config --> Settings[Settings and validation]
    Config --> Levels[Level settings: at least 10]
    Settings --> Defaults[Default values and limits]
    Levels --> Defaults

    click Arguments call navigate("../src/parser/arguments.py")
    click Loader call navigate("../src/parser/loader.py")
    click Config call navigate("../src/parser/config.py")
    click Settings call navigate("../src/parser/settings.py")
    click Levels call navigate("../src/parser/levels.py")
    click Defaults call navigate("../src/default_values.py")
```

## Source

- `../src/parser/arguments.py` — `read_config_path`: checks that the program
  gets exactly one `.json` file
- `../src/parser/loader.py` — reads the file and warns about missing keys
- `../src/parser/config.py` — `Config`: the game rules and the level settings
- `../src/parser/settings.py` — checks each value of the file
- `../src/parser/levels.py` — `LevelSpec`: size, seed, time and pacgums of each
  level
- `../src/default_values.py` — every default value and limit
