"""Lesson 05 exercise: route logs to the right places.

Complete `setup(console_stream, errors_path)` so that the ROOT logger has two handlers:
  1. a StreamHandler on `console_stream`: INFO and above, format "%(levelname)s:%(message)s"
  2. a FileHandler on `errors_path` (mode "w", utf-8): ERROR and above, format "%(name)s|%(message)s"
Also set the root logger's level so that DEBUG messages are not created at all.

Then implement `ListHandler.emit` (a custom handler that stores FORMATTED lines).

Run:  python lessons/05_handlers/exercise.py
"""
import io
import logging
from pathlib import Path


class ListHandler(logging.Handler):
    def __init__(self):
        super().__init__()
        self.lines = []

    def emit(self, record):
        pass  # TODO: append the formatted record; on failure call self.handleError(record)


def setup(console_stream, errors_path):
    root = logging.getLogger()
    # TODO


# ---------------------------------------------------------------- self-check
if __name__ == "__main__":
    errors_path = Path(__file__).parent / "logs" / "errors.log"
    errors_path.parent.mkdir(exist_ok=True)
    console = io.StringIO()
    setup(console, errors_path)

    lh = ListHandler()
    lh.setFormatter(logging.Formatter("<%(levelname)s>"))
    logging.getLogger().addHandler(lh)

    log = logging.getLogger("billing")
    log.debug("d")
    log.info("i")
    log.warning("w")
    log.error("e")
    logging.shutdown()

    assert console.getvalue().splitlines() == ["INFO:i", "WARNING:w", "ERROR:e"], console.getvalue()
    errors = errors_path.read_text(encoding="utf-8").splitlines() if errors_path.exists() else []
    assert errors == ["billing|e"], errors
    assert lh.lines == ["<INFO>", "<WARNING>", "<ERROR>"], lh.lines
    assert logging.getLogger().level == logging.INFO, "root level should be INFO"
    print("All checks passed! On to lesson 06.")
