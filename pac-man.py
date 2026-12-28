import sys

try:
    from src.logic.game import LevelPreview
    from src.logic.highscores_save import JsonHighscores
    from src.logic.level import LevelGenerator
    from src.packaged import use_packaged_config
    from src.parser import load_config, read_config_path
    from src.ui.app import run_ui
except ImportError as error:
    sys.exit(f"Error: {error}. Run 'make install' and try again.")


def main() -> int:
    """Load the configuration and open the game window."""
    use_packaged_config()
    path = read_config_path()
    if path is None:
        return 1
    config = load_config(path)
    run_ui(lambda: LevelPreview(config.game, LevelGenerator(config.levels)),
           JsonHighscores(config.game.highscore_filename))
    return 0


if __name__ == "__main__":
    sys.exit(main())
