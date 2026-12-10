"""Lesson 11 exercise: be a good app when using a bad library.

`badlib` (next to this file) misbehaves: it forces DEBUG, adds its own handler and prints.
You can't edit badlib. In `tame_badlib()`, using only the logging API:
  1. remove badlib's own handlers, so its records reach YOUR root handler only
  2. reset its level, so it inherits from root (hint: logging.NOTSET)

Bonus question: what can't you fix from the outside? Fill in UNFIXABLE.

Run:  python lessons/11_libraries_vs_apps/exercise.py
"""
import contextlib
import io
import logging

import badlib

UNFIXABLE = None  # TODO: a string naming what logging configuration can't control


def tame_badlib():
    pass  # TODO


# ---------------------------------------------------------------- self-check
if __name__ == "__main__":
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        h = logging.StreamHandler(out)
        h.setFormatter(logging.Formatter("APP %(name)s %(levelname)s %(message)s"))
        logging.basicConfig(level=logging.INFO, handlers=[h])
        tame_badlib()
        badlib.logger.debug("should be hidden: root is INFO")
        badlib.logger.info("routed through the app")
        badlib.compute(2)

    lines = out.getvalue().splitlines()
    assert "APP badlib INFO routed through the app" in lines, lines
    assert not badlib.logger.handlers, "badlib's handler is still attached"
    assert not any(line.startswith("BADLIB") for line in lines), "badlib's handler is still attached"
    assert not any("DEBUG" in line for line in lines), "badlib still forces DEBUG"
    assert UNFIXABLE and "print" in UNFIXABLE.lower()
    print("All checks passed! On to lesson 12.")
