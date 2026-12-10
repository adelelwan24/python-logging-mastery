"""Lesson 09 exercise: translate a hand-wired setup into dictConfig.

The function `hand_wired()` below builds a logging setup by hand.
Write `CONFIG`, a dictConfig dict that produces exactly the same behavior:
  - root: level WARNING, handler "console"
  - "console": StreamHandler to ext://sys.stdout, format "%(levelname)s|%(name)s|%(message)s"
  - logger "api": level DEBUG, propagates to root
  - logger "api.metrics": its own handler "metrics" (StreamHandler to stdout, format
    "METRIC %(message)s"), level INFO, and propagate False
  - existing loggers must NOT be disabled

Run:  python lessons/09_dictconfig/exercise.py
"""
import logging
import logging.config
import sys

CONFIG = {
    "version": 1,
    # TODO
}


def hand_wired():
    """Reference implementation (don't use it; reproduce it in CONFIG)."""
    console = logging.StreamHandler(sys.stdout)
    console.setFormatter(logging.Formatter("%(levelname)s|%(name)s|%(message)s"))
    root = logging.getLogger()
    root.setLevel(logging.WARNING)
    root.addHandler(console)
    logging.getLogger("api").setLevel(logging.DEBUG)
    metrics = logging.StreamHandler(sys.stdout)
    metrics.setFormatter(logging.Formatter("METRIC %(message)s"))
    m = logging.getLogger("api.metrics")
    m.setLevel(logging.INFO)
    m.addHandler(metrics)
    m.propagate = False


# ---------------------------------------------------------------- self-check
if __name__ == "__main__":
    import contextlib
    import io

    existing = logging.getLogger("worker")        # created before configuration

    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        logging.config.dictConfig(CONFIG)
        logging.getLogger("api").debug("a")
        logging.getLogger("api.users").info("b")
        logging.getLogger("api.metrics").debug("hidden")
        logging.getLogger("api.metrics").info("latency=12ms")
        logging.getLogger("other").info("hidden")
        existing.warning("still alive")

    expected = ["DEBUG|api|a", "INFO|api.users|b", "METRIC latency=12ms", "WARNING|worker|still alive"]
    got = out.getvalue().splitlines()
    assert got == expected, f"\nexpected: {expected}\ngot:      {got}"
    print("All checks passed! On to lesson 10.")
