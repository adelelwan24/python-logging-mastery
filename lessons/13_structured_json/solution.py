"""Lesson 13 solution."""
import io
import json
import logging
from datetime import datetime, timezone

_RESERVED = set(vars(logging.LogRecord("", 0, "", 0, "", (), None))) | {"message", "asctime", "taskName"}


class MyJsonFormatter(logging.Formatter):
    def format(self, record):
        ts = datetime.fromtimestamp(record.created, tz=timezone.utc)
        payload = {
            "time": ts.isoformat(timespec="milliseconds").replace("+00:00", "Z"),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
        }
        payload.update({k: v for k, v in vars(record).items() if k not in _RESERVED})
        if record.exc_info:
            exc_type, exc, _tb = record.exc_info
            payload["error"] = {
                "type": exc_type.__name__,
                "message": str(exc),
                "traceback": self.formatException(record.exc_info),
            }
        return json.dumps(payload, default=str)


if __name__ == "__main__":
    import re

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
    assert "args" not in a and "levelno" not in a
    assert b["error"]["type"] == "ValueError"
    assert "invalid literal" in b["error"]["message"]
    assert "Traceback" in b["error"]["traceback"]
    print("All checks passed! On to lesson 14.")
