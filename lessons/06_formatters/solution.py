"""Lesson 06 solution."""
import copy
import io
import logging
import re
import time


class ShortLevelFormatter(logging.Formatter):
    def format(self, record):
        record = copy.copy(record)          # don't modify the record shared with other handlers
        record.level_letter = record.levelname[0]
        return super().format(record)


class UTCISOFormatter(logging.Formatter):
    converter = time.gmtime

    def formatTime(self, record, datefmt=None):
        return time.strftime("%Y-%m-%dT%H:%M:%SZ", self.converter(record.created))


if __name__ == "__main__":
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
    assert lines[0][11:13] == utc_hour
    print("All checks passed! On to lesson 07.")
