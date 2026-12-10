"""badlib: a library that does everything WRONG. Used by the exercise."""
import logging
import sys

logger = logging.getLogger("badlib")
logger.setLevel(logging.DEBUG)                     # wrong: forces DEBUG on its users
_h = logging.StreamHandler(sys.stdout)             # wrong: adds its own output
_h.setFormatter(logging.Formatter("BADLIB %(message)s"))
logger.addHandler(_h)


def compute(x):
    logger.debug("computing %s", x)
    print("badlib: debug print!")                  # wrong: print() for diagnostics
    return x * 2
