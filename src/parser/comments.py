import re

# Strings are matched first so that "#" or "//" inside them survive.
_TOKEN = re.compile(
    r'(?P<string>"(?:\\.|[^"\\\n])*")'
    r'|/\*.*?\*/'
    r'|//[^\n]*'
    r'|#[^\n]*',
    re.DOTALL,
)


def _replace(match: re.Match[str]) -> str:
    """Keep strings; blank comments but preserve their line breaks."""
    if match.group("string") is not None:
        return match.group()
    return " " + "\n" * match.group().count("\n")


def strip_comments(text: str) -> str:
    """Return *text* without ``#``, ``//`` and ``/* */`` comments.

    Line numbers are preserved, so JSON errors point at the right line.

    Args:
        text: Raw content of the configuration file.

    Returns:
        The same document as plain JSON.
    """
    return _TOKEN.sub(_replace, text)
