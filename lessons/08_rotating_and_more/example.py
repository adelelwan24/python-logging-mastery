"""Lesson 08 example: size rotation, gzip rotator, and MemoryHandler ("context before the error").

Run:  python lessons/08_rotating_and_more/example.py
"""
import gzip
import logging
import os
import shutil
import sys
from logging.handlers import MemoryHandler, RotatingFileHandler
from pathlib import Path

LOG_DIR = Path(__file__).parent / "logs"
shutil.rmtree(LOG_DIR, ignore_errors=True)
LOG_DIR.mkdir()


def isolated_logger(name, *handlers):
    lg = logging.getLogger(name)
    lg.handlers = list(handlers)
    lg.propagate = False
    lg.setLevel(logging.DEBUG)
    return lg


def size_rotation():
    print("--- 1. RotatingFileHandler: maxBytes=200, backupCount=3 ---")
    h = RotatingFileHandler(LOG_DIR / "size.log", maxBytes=200, backupCount=3, encoding="utf-8")
    h.setFormatter(logging.Formatter("%(message)s"))
    lg = isolated_logger("rot.size", h)
    for i in range(40):
        lg.info("line %02d: some padding text", i)
    h.close()
    for f in sorted(LOG_DIR.glob("size.log*")):
        first = f.read_text(encoding="utf-8").splitlines()[0]
        print(f"  {f.name:<12} {f.stat().st_size:>4} bytes, starts with: {first!r}")
    print("  -> the oldest lines (00, 01, ...) were deleted; only 4 files remain")


def gzip_rotation():
    print("\n--- 2. namer + rotator: compress rotated files ---")

    def namer(default_name):
        return default_name + ".gz"

    def rotator(source, dest):
        with open(source, "rb") as src, gzip.open(dest, "wb") as dst:
            shutil.copyfileobj(src, dst)
        os.remove(source)

    h = RotatingFileHandler(LOG_DIR / "zipped.log", maxBytes=300, backupCount=2, encoding="utf-8")
    h.namer, h.rotator = namer, rotator
    h.setFormatter(logging.Formatter("%(message)s"))
    lg = isolated_logger("rot.gzip", h)
    for i in range(30):
        lg.info("event %02d with a reasonably long message body", i)
    h.close()
    for f in sorted(LOG_DIR.glob("zipped.log*")):
        print(f"  {f.name:<16} {f.stat().st_size:>4} bytes")


def memory_handler():
    print("\n--- 3. MemoryHandler: DEBUG lines appear only when an ERROR happens ---")
    console = logging.StreamHandler(sys.stdout)
    console.setFormatter(logging.Formatter("  %(levelname)-7s %(message)s"))
    mem = MemoryHandler(capacity=100, flushLevel=logging.ERROR, target=console,
                        flushOnClose=False)
    lg = isolated_logger("rot.memory", mem)

    print("  request 1 (succeeds): buffered, nothing printed")
    lg.debug("parsed body")
    lg.debug("loaded user 7")
    mem.buffer.clear()             # request finished OK: throw the context away

    print("  request 2 (fails): the buffer is flushed, so you get full context")
    lg.debug("parsed body")
    lg.debug("loaded user 9")
    lg.debug("calling payment gateway")
    lg.error("payment gateway returned 502")
    mem.close()


if __name__ == "__main__":
    size_rotation()
    gzip_rotation()
    memory_handler()
