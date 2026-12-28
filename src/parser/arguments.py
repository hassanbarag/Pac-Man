import sys


def read_config_path() -> str | None:
    """Return the configuration file given on the command line.

    Returns:
        The path, or None after printing what is wrong with the arguments.
    """
    if len(sys.argv) != 2:
        print("Usage: python3 pac-man.py config.json", file=sys.stderr)
        return None
    path = sys.argv[1]
    if not path.lower().endswith(".json"):
        print("Error: the configuration file must be a .json file.",
              file=sys.stderr)
        return None
    return path
