"""Lesson 13 exercise: build your own JSON formatter (don't import jsonlog!).

Implement `MyJsonFormatter.format(record)` so that each record becomes ONE line of JSON with:
  - "time":    UTC ISO 8601 with a 'Z' suffix, e.g. "2026-12-10T14:03:22.511Z"
  - "level":   the level name
  - "logger":  the logger name
  - "message": the fully formatted message (args applied)
  - every `extra=` field, at the top level
  - "error":   ONLY if there is an exception: {"type": "ValueError", "message": "...", "traceback": "..."}
And it must never crash on values that are not JSON-serializable.

Run:  python lessons/13_structured_json/exercise.py
"""
import io
import json
import logging


class MyJsonFormatter(logging.Formatter):
    def format(self, record):
        return "{}"  # TODO


# ---------------------------------------------------------------- self-check
if __name__ == "__main__":
    import re
    from datetime import datetime

    buf = io.StringIO()
    h = logging.StreamHandler(buf)
    h.setFormatter(MyJsonFormatter())
    log = logging.getLogger("ex13")
    log.handlers, log.propagate, log.level = [h], False, logging.INFO

    log.info("user %s logged in", "ada", extra={"user_id": 7, "seen": datetime(2026, 1, 1)})
    try:
        int("x")
    except ValueError:
        log.exception("parse failed")

    a, b = [json.loads(line) for line in buf.getvalue().splitlines()]

    assert re.fullmatch(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d\.\d{3}Z", a.get("time", "")), a.get("time")
    assert a["level"] == "INFO" and a["logger"] == "ex13"
    assert a["message"] == "user ada logged in"
    assert a["user_id"] == 7 and a["seen"].startswith("2026-01-01")
    assert "error" not in a
    assert "args" not in a and "levelno" not in a, "don't dump the built-in record attributes"
    assert b["error"]["type"] == "ValueError"
    assert "invalid literal" in b["error"]["message"]
    assert "Traceback" in b["error"]["traceback"]
    print("All checks passed! On to lesson 14.")
