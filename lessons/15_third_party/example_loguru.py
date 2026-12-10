"""Lesson 15 example (part B): loguru.

Run:  python lessons/15_third_party/example_loguru.py
"""
import inspect
import json
import logging
import shutil
import sys
from pathlib import Path

from loguru import logger

LOG_DIR = Path(__file__).parent / "logs"


def part1_sinks():
    print("--- 1. Replace the default sink with your own ---")
    logger.remove()                                  # drop the default stderr sink
    logger.add(sys.stdout, level="INFO", colorize=False,
               format="{time:HH:mm:ss} | {level: <7} | {name}:{function}:{line} | {message}")
    logger.debug("hidden (level INFO)")
    logger.info("order {} placed for {amount:.2f}", 42, amount=19.99)   # {}-style
    logger.success("loguru even has a SUCCESS level")


def part2_bind_and_json():
    print("\n--- 2. bind() for context, serialize=True for JSON ---")
    logger.remove()
    logger.add(sys.stdout, colorize=False, format="{level} {message} | user={extra[user]}",
               filter=lambda r: "user" in r["extra"])
    logger.add(lambda msg: print("  JSON:", json.loads(msg)["record"]["extra"]), serialize=True)
    log = logger.bind(user="ada")
    log.info("cart viewed")
    with logger.contextualize(request_id="r-123"):   # contextvars under the hood
        log.info("inside a request")


def part3_files():
    print("\n--- 3. Rotation, retention and compression are built in ---")
    shutil.rmtree(LOG_DIR, ignore_errors=True)
    logger.remove()
    sink_id = logger.add(LOG_DIR / "loguru_{time:YYYYMMDD}.log", rotation="1 KB", retention=3,
                         compression="zip", encoding="utf-8", format="{message}")
    for i in range(100):
        logger.info("line {} with some padding to fill the file", i)
    logger.remove(sink_id)                           # closes the file
    for f in sorted(LOG_DIR.iterdir()):
        print(f"  {f.name}")


def part4_catch():
    print("\n--- 4. @logger.catch: log any exception with variable values ---")
    logger.remove()
    logger.add(sys.stdout, colorize=False, backtrace=False, diagnose=True,
               format="{level} {message}")

    @logger.catch(reraise=False)
    def divide(a, b):
        return a / b

    divide(1, 0)


class InterceptHandler(logging.Handler):
    """The standard recipe: send stdlib records (from libraries) into loguru."""

    def emit(self, record):
        try:
            level = logger.level(record.levelname).name
        except ValueError:
            level = record.levelno
        frame, depth = inspect.currentframe(), 0
        while frame and (depth == 0 or frame.f_code.co_filename == logging.__file__):
            frame = frame.f_back
            depth += 1
        (logger.opt(depth=depth, exception=record.exc_info)
               .bind(stdlib_logger=record.name)          # keep the original logger name
               .log(level, record.getMessage()))


def part5_intercept_stdlib():
    print("\n--- 5. Intercept stdlib logging so library logs reach loguru's sinks ---")
    logger.remove()
    logger.add(sys.stdout, colorize=False, format="LOGURU {level} [{extra[stdlib_logger]}] {message}")
    logging.basicConfig(handlers=[InterceptHandler()], level=0, force=True)
    logging.getLogger("requests.fake").warning("a library using plain stdlib logging")


if __name__ == "__main__":
    part1_sinks()
    part2_bind_and_json()
    part3_files()
    part4_catch()
    part5_intercept_stdlib()
