"""Lesson 05 example: console + file handlers with different levels, and a custom handler.

Run:  python lessons/05_handlers/example.py
"""
import logging
import sys
from pathlib import Path

LOG_DIR = Path(__file__).parent / "logs"
LOG_DIR.mkdir(exist_ok=True)
LOG_FILE = LOG_DIR / "app.log"


class ErrorCounter(logging.Handler):
    """A custom handler: it doesn't write anything, it just counts records by level."""

    def __init__(self, level=logging.NOTSET):
        super().__init__(level)
        self.counts = {}

    def emit(self, record):
        self.counts[record.levelname] = self.counts.get(record.levelname, 0) + 1


def setup():
    root = logging.getLogger()
    root.setLevel(logging.DEBUG)                      # gate 1: let everything reach the handlers

    console = logging.StreamHandler(sys.stdout)
    console.setLevel(logging.INFO)                    # console: INFO and above
    console.setFormatter(logging.Formatter("CONSOLE %(levelname)-7s %(message)s"))

    file = logging.FileHandler(LOG_FILE, mode="w", encoding="utf-8")
    file.setLevel(logging.DEBUG)                      # file: everything
    file.setFormatter(logging.Formatter("%(asctime)s %(name)s %(levelname)s %(message)s"))

    counter = ErrorCounter(level=logging.WARNING)     # counter: WARNING and above

    for h in (console, file, counter):
        root.addHandler(h)
    return counter


if __name__ == "__main__":
    counter = setup()
    log = logging.getLogger("app.worker")

    log.debug("connecting to db (file only)")
    log.info("processing 3 items")
    log.warning("item 2 looks odd")
    log.error("item 3 failed")
    log.error("item 3 failed again")

    print("\n--- what the custom handler counted ---")
    print(counter.counts)

    print("\n--- handlers on root ---")
    for h in logging.getLogger().handlers:
        print(f"  {type(h).__name__:<14} level={logging.getLevelName(h.level)}")

    logging.shutdown()   # flush and close the file before reading it
    print(f"\n--- {LOG_FILE.name} (includes DEBUG) ---")
    print(LOG_FILE.read_text(encoding="utf-8"))
