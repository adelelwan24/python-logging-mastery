"""Lesson 08 exercise: a production-style file setup.

Part 1. Complete `build_app_handler(log_dir)`:
  `app.log`: RotatingFileHandler, max 1000 bytes, keep 2 backups, utf-8,
  format "%(levelname)s %(message)s".

Part 2. A plain MemoryHandler ALSO flushes when its buffer is full, so a quiet
  error log would slowly fill with DEBUG noise. Fix that with a subclass:

  `LastNOnError(capacity, flushLevel, target)` must:
    - keep only the LAST `capacity` records (drop the oldest when full)
    - write them to `target` only when a record >= flushLevel arrives
  Hints: override shouldFlush(record) to check only the level, and override
  emit(record) to append and then trim self.buffer. Use self.acquire()/self.release()
  (or `with self.lock:`) when you touch the buffer.

Run:  python lessons/08_rotating_and_more/exercise.py
"""
import logging
import shutil
from logging.handlers import MemoryHandler, RotatingFileHandler  # noqa: F401
from pathlib import Path


def build_app_handler(log_dir):
    return logging.NullHandler()  # TODO


class LastNOnError(MemoryHandler):
    pass  # TODO


# ---------------------------------------------------------------- self-check
if __name__ == "__main__":
    log_dir = Path(__file__).parent / "logs" / "exercise"
    shutil.rmtree(log_dir, ignore_errors=True)
    log_dir.mkdir(parents=True)

    errors_file = logging.FileHandler(log_dir / "errors.log", encoding="utf-8")
    errors_file.setFormatter(logging.Formatter("%(levelname)s %(message)s"))
    last_n = LastNOnError(capacity=4, flushLevel=logging.ERROR, target=errors_file)

    lg = logging.getLogger("ex08")
    lg.handlers = [build_app_handler(log_dir), last_n]
    lg.propagate = False
    lg.setLevel(logging.DEBUG)

    for i in range(60):
        lg.debug("background noise line number %03d", i)
    quiet = (log_dir / "errors.log").read_text(encoding="utf-8")
    assert quiet == "", "errors.log must stay empty until an ERROR happens"

    lg.info("about to fail")
    lg.error("it failed")
    for h in lg.handlers:
        h.close()
    errors_file.close()

    rotated = sorted(p.name for p in log_dir.glob("app.log*"))
    assert rotated == ["app.log", "app.log.1", "app.log.2"], rotated
    errors = (log_dir / "errors.log").read_text(encoding="utf-8").splitlines()
    assert errors == ["DEBUG background noise line number 058",
                      "DEBUG background noise line number 059",
                      "INFO about to fail",
                      "ERROR it failed"], errors
    print("All checks passed! On to lesson 09.")
