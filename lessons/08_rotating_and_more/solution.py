"""Lesson 08 solution."""
import logging
import shutil
from logging.handlers import MemoryHandler, RotatingFileHandler
from pathlib import Path


def build_app_handler(log_dir):
    h = RotatingFileHandler(log_dir / "app.log", maxBytes=1000, backupCount=2, encoding="utf-8")
    h.setFormatter(logging.Formatter("%(levelname)s %(message)s"))
    return h


class LastNOnError(MemoryHandler):
    """Keeps a sliding window of the last `capacity` records and writes it out on an error."""

    def __init__(self, capacity, flushLevel=logging.ERROR, target=None):
        super().__init__(capacity, flushLevel=flushLevel, target=target, flushOnClose=False)

    def shouldFlush(self, record):
        return record.levelno >= self.flushLevel          # never flush just because it is full

    def emit(self, record):
        with self.lock:
            self.buffer.append(record)
            del self.buffer[:-self.capacity]               # keep only the newest `capacity`
        if self.shouldFlush(record):
            self.flush()


if __name__ == "__main__":
    log_dir = Path(__file__).parent / "logs" / "solution"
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
