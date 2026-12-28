import json
import logging

from .comments import strip_comments
from .config import Config

logger = logging.getLogger(__name__)

MAX_CONFIG_CHARS = 1_000_000


def _read_data(path: str) -> dict[str, object] | None:
    """Return the JSON object stored in *path*, or None after a warning.

    A blank file counts as an empty object, so missing keys are listed.
    """
    try:
        with open(path, "r", encoding="utf-8-sig") as file:
            text = file.read(MAX_CONFIG_CHARS + 1)
        if len(text) > MAX_CONFIG_CHARS:
            logger.warning("Config: '%s' is too large.", path)
            return None
        clean_text = strip_comments(text)
        if not clean_text.strip():
            logger.warning("Config: '%s' is empty.", path)
            return {}
        data = json.loads(clean_text)
    except FileNotFoundError:
        logger.warning("Config: '%s' not found.", path)
        return None
    except OSError as error:
        logger.warning("Config: cannot read '%s' (%s).", path, error.strerror)
        return None
    except (ValueError, RecursionError) as error:
        # ValueError covers bad JSON and bad UTF-8. JSON stops at the first
        # syntax error, so only that one can be reported.
        logger.warning("Config: '%s' is not valid JSON (%s).", path, error)
        return None
    if not isinstance(data, dict):
        logger.warning("Config: '%s' must contain a JSON object.", path)
        return None
    return data


def load_config(path: str) -> Config:
    """Load the configuration from *path*; never raise on bad input.

    Args:
        path: JSON file, comments allowed.

    Returns:
        The game settings and the level settings; defaults replace
        missing or invalid values.
    """
    data = _read_data(path)
    if data is None:
        logger.warning("Config: using the default value of every setting "
                       "(%s).", ", ".join(Config.key_names()))
        return Config.from_data({})
    missing = [name for name in Config.key_names() if name not in data]
    if missing:
        logger.warning("Config: missing %s; using defaults.",
                       ", ".join(missing))
    return Config.from_data(data)
