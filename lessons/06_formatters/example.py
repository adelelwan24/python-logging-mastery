"""Lesson 06 example: styles, UTC/ISO timestamps, colors, one-line tracebacks.

Run:  python lessons/06_formatters/example.py
"""
import copy
import logging
import sys
import time
from datetime import datetime, timezone


def demo(formatter, title):
    """Log a few lines through a fresh logger that uses `formatter`."""
    print(f"\n--- {title} ---")
    logger = logging.getLogger(f"demo.{title}")
    logger.propagate = False
    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(formatter)
    logger.addHandler(handler)
    logger.setLevel(logging.DEBUG)
    logger.info("order %s placed", 42)
    logger.warning("stock low")
    return logger


class ISOFormatter(logging.Formatter):
    """ISO 8601 timestamps in UTC with milliseconds: 2026-12-10T14:03:22.511+00:00"""

    def formatTime(self, record, datefmt=None):
        dt = datetime.fromtimestamp(record.created, tz=timezone.utc)
        return dt.isoformat(timespec="milliseconds")


class UTCFormatter(logging.Formatter):
    converter = time.gmtime


class ColorFormatter(logging.Formatter):
    COLORS = {"DEBUG": "\033[36m", "INFO": "\033[32m", "WARNING": "\033[33m",
              "ERROR": "\033[31m", "CRITICAL": "\033[1;41m"}
    RESET = "\033[0m"

    def format(self, record):
        # Work on a COPY: the same record object is shared with every other handler.
        record = copy.copy(record)
        color = self.COLORS.get(record.levelname, "")
        record.levelname = f"{color}{record.levelname:<8}{self.RESET}"
        return super().format(record)


class OneLineExceptionFormatter(logging.Formatter):
    """Put tracebacks on one line, so log aggregators keep them as a single event."""

    def formatException(self, exc_info):
        return " | " + super().formatException(exc_info).replace("\n", " \\n ")

    def format(self, record):
        return super().format(record).replace("\n", " \\n ")


if __name__ == "__main__":
    demo(logging.Formatter("%(levelname)-8s %(name)s: %(message)s"), "percent style")
    demo(logging.Formatter("{levelname:>8} | {name} | {message}", style="{"), "brace style")
    demo(logging.Formatter("$levelname -> $message", style="$"), "dollar style")
    demo(logging.Formatter("%(asctime)s.%(msecs)03d %(message)s", datefmt="%H:%M:%S"),
         "local time with msecs")
    demo(UTCFormatter("%(asctime)s UTC %(message)s"), "UTC")
    demo(ISOFormatter("%(asctime)s %(levelname)s %(message)s"), "ISO 8601")
    demo(ColorFormatter("%(levelname)s %(message)s"), "colors")

    fmt = logging.Formatter("%(levelname)s user=%(user)s %(message)s", defaults={"user": "-"})
    lg = demo(fmt, "defaults for missing fields")
    lg.info("now with a user", extra={"user": "ada"})

    lg = demo(OneLineExceptionFormatter("%(levelname)s %(message)s"), "one-line traceback")
    try:
        1 / 0
    except ZeroDivisionError:
        lg.exception("math failed")
