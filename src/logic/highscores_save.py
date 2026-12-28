import json

from src.ui.protocols import HighscoreEntry

MAX_ENTRIES = 10


class JsonHighscores:
    """Top-10 table stored in a JSON file; satisfies ui.HighscoreStore."""

    def __init__(self, filename: str) -> None:
        """Remember where the table lives on disk."""
        self._filename = filename

    def load(self) -> list[HighscoreEntry]:
        """Return the valid entries, best first (empty if no/bad file)."""
        try:
            with open(self._filename, "r", encoding="utf-8") as f:
                data = json.load(f)
        except (OSError, ValueError):
            return []
        if not isinstance(data, list):
            return []
        entries = [
            HighscoreEntry(str(item["name"]), int(item["score"]),
                           item.get("cheated") is True)
            for item in data
            if isinstance(item, dict)
            and isinstance(item.get("name"), str)
            and isinstance(item.get("score"), int)
        ]
        entries.sort(key=lambda e: e.score, reverse=True)
        return entries[:MAX_ENTRIES]

    def add(self, name: str, score: int, cheated: bool = False) -> None:
        """Insert a score, keep the best 10 and write the file."""
        entries = self.load()
        entries.append(HighscoreEntry(name, score, cheated))
        entries.sort(key=lambda e: e.score, reverse=True)
        data = [{"name": e.name, "score": e.score, "cheated": e.cheated}
                for e in entries[:MAX_ENTRIES]]
        with open(self._filename, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)
