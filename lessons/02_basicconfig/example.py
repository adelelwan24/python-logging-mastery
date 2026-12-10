"""Lesson 02 example: basicConfig, its options, and the "only once" trap.

Run:  python lessons/02_basicconfig/example.py
"""
import logging
import sys
from pathlib import Path

LOG_DIR = Path(__file__).parent / "logs"
LOG_DIR.mkdir(exist_ok=True)

print("--- 1. A typical setup: level, format and date format, to stdout ---")
logging.basicConfig(
    level=logging.DEBUG,
    format="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
    datefmt="%H:%M:%S",
    stream=sys.stdout,
)
logging.debug("debug is visible now")
logging.info("so is info")

print("\n--- 2. The trap: a second call is silently ignored ---")
logging.basicConfig(level=logging.ERROR, format="NEW FORMAT %(message)s")
logging.info("still the OLD format and still at DEBUG level: the call above did nothing")

print("\n--- 3. force=True replaces the old configuration ---")
logging.basicConfig(level=logging.WARNING, format="[%(levelname)s] %(message)s",
                    stream=sys.stdout, force=True)
logging.info("hidden: the level is now WARNING")
logging.warning("new format applied")

print("\n--- 4. '{' style formatting ---")
logging.basicConfig(format="{levelname:>8} :: {message}", style="{",
                    stream=sys.stdout, level=logging.INFO, force=True)
logging.info("curly-brace templates work too")

print("\n--- 5. Logging to a file ---")
log_file = LOG_DIR / "example.log"
logging.basicConfig(filename=log_file, filemode="w", encoding="utf-8",
                    level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s",
                    force=True)
logging.info("this line goes to the file")
logging.warning("so does this one, with non-ASCII text: café")
logging.shutdown()  # flush and close the file before reading it
print(f"Contents of {log_file.name}:")
print(log_file.read_text(encoding="utf-8"))
