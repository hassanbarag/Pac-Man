import os
import sys


def use_packaged_config() -> None:
    """Let the packaged game start without arguments (double click).

    Only in a PyInstaller build: work from the folder of the executable.
    """
    if getattr(sys, "frozen", False) and len(sys.argv) == 1:
        os.chdir(os.path.dirname(sys.executable))
        sys.argv.append("config.json")
