"""Lesson 06 exercise: build two custom formatters.

1. `ShortLevelFormatter`: show the level as one letter in brackets: [D] [I] [W] [E] [C].
   Template to use: "[%(level_letter)s] %(name)s: %(message)s"
   Hint: override format(); copy the record, add an attribute, call super().format().

2. `UTCISOFormatter`: %(asctime)s must look like 2026-01-31T09:05:00Z (UTC, no milliseconds).
   Hint: override formatTime() or set `converter` and `default_time_format`.

Run:  python lessons/06_formatters/exercise.py
"""
import io
import logging
import re


class ShortLevelFormatter(logging.Formatter):
    pass  # TODO


class UTCISOFormatter(logging.Formatter):
    pass  # TODO


# ---------------------------------------------------------------- self-check
if __name__ == "__main__":
    import time

    def run(formatter, *calls):
        stream = io.StringIO()
        h = logging.StreamHandler(stream)
        h.setFormatter(formatter)
        lg = logging.getLogger("ex06")
        lg.handlers = [h]
        lg.propagate = False
        lg.setLevel(logging.DEBUG)
        for level, msg in calls:
            lg.log(level, msg)
        return stream.getvalue().splitlines()

    lines = run(ShortLevelFormatter("[%(level_letter)s] %(name)s: %(message)s"),
                (logging.DEBUG, "a"), (logging.WARNING, "b"), (logging.CRITICAL, "c"))
    assert lines == ["[D] ex06: a", "[W] ex06: b", "[C] ex06: c"], lines

    lines = run(UTCISOFormatter("%(asctime)s %(message)s"), (logging.INFO, "x"))
    assert re.fullmatch(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ x", lines[0]), lines[0]
    utc_hour = time.strftime("%H", time.gmtime())
    assert lines[0][11:13] == utc_hour, "timestamp must be in UTC"
    print("All checks passed! On to lesson 07.")
