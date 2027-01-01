"""Remembers your wins and your longest rally between games."""
import json
import os
from pathlib import Path


def default_path():
    return Path(os.environ.get("PONG_RECORDS") or Path.home() / ".pong.json")


class Records:
    def __init__(self, path=None):
        self.path = Path(path) if path else default_path()
        self.rally = 0
        self.levels = {}  # level: [won, lost]
        try:
            saved = json.loads(self.path.read_text("utf-8"))
            self.rally = int(saved["rally"])
            self.levels = {str(k): [int(v[0]), int(v[1])] for k, v in saved["levels"].items()}
        except (OSError, ValueError, KeyError, TypeError, AttributeError, IndexError):
            pass  # no games yet, or a file that isn't ours to trust

    def add(self, level, won, rally):
        """Save a finished match against the computer. True when the rally is a record."""
        best = rally > self.rally
        self.rally = max(self.rally, rally)
        self.levels.setdefault(level, [0, 0])[0 if won else 1] += 1
        try:
            self.path.write_text(
                json.dumps({"rally": self.rally, "levels": self.levels}), "utf-8")
        except OSError:
            pass  # a folder we can't write to is no reason to stop the game
        return best

    def lines(self):
        """What the menu shows, empty before the first match."""
        if not self.levels:
            return ()
        won = "    ".join(f"{level} {self.levels[level][0]}-{self.levels[level][1]}"
                          for level in ("easy", "medium", "hard") if level in self.levels)
        return (f"Won-lost: {won}", f"Longest rally: {self.rally}")
