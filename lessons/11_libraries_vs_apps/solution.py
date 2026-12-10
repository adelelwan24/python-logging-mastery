"""Lesson 11 solution."""
import contextlib
import io
import logging

import badlib

UNFIXABLE = "the print() call: it bypasses logging entirely"


def tame_badlib():
    lg = logging.getLogger("badlib")
    for handler in list(lg.handlers):
        lg.removeHandler(handler)
        handler.close()
    lg.setLevel(logging.NOTSET)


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
    assert not any(line.startswith("BADLIB") for line in lines)
    assert not any("DEBUG" in line for line in lines)
    assert UNFIXABLE and "print" in UNFIXABLE.lower()
    print("All checks passed! On to lesson 12.")
