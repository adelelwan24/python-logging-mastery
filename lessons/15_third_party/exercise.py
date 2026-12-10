"""Lesson 15 exercise: structlog processors and a loguru sink.

Part A: structlog. Write two processors (signature: (logger, method_name, event_dict) -> event_dict):
  1. `redact(logger, method_name, event_dict)`: replace the value of any key named
     "password", "token" or "card" with "***".
  2. `drop_debug_in_prod(logger, method_name, event_dict)`: if PROD is True, drop events
     logged with .debug() (hint: method_name, and raise structlog.DropEvent).
  Then list them in `PROCESSORS` (before the renderer).

Part B: loguru. Implement `collect_warnings(messages)`: add a loguru sink that is a
  FUNCTION appending "LEVEL:message" for WARNING and above to `messages`, and return
  the sink id. (A function sink receives a message string; message.record["level"].name
  and message.record["message"] hold what you need.)

Run:  python lessons/15_third_party/exercise.py
"""
import io
import json

import structlog
from loguru import logger

PROD = True


def redact(logger, method_name, event_dict):
    return event_dict  # TODO


def drop_debug_in_prod(logger, method_name, event_dict):
    return event_dict  # TODO


PROCESSORS = [
    # TODO: add your two processors here
    structlog.processors.JSONRenderer(sort_keys=True),
]


def collect_warnings(messages):
    return None  # TODO: return logger.add(...)


# ---------------------------------------------------------------- self-check
if __name__ == "__main__":
    buf = io.StringIO()
    structlog.configure(processors=PROCESSORS,
                        logger_factory=structlog.PrintLoggerFactory(file=buf))
    log = structlog.get_logger()
    log.info("login", user="ada", password="hunter2")
    log.debug("noisy", detail=1)
    log.info("paid", card="4111111111111111", amount=10)

    events = [json.loads(line) for line in buf.getvalue().splitlines()]
    assert [e["event"] for e in events] == ["login", "paid"], events
    assert events[0]["password"] == "***" and events[0]["user"] == "ada"
    assert events[1]["card"] == "***" and events[1]["amount"] == 10

    logger.remove()
    got = []
    sink_id = collect_warnings(got)
    assert sink_id is not None, "return the id from logger.add()"
    logger.info("fine")
    logger.warning("disk {}% full", 91)
    logger.error("boom")
    logger.remove(sink_id)
    assert got == ["WARNING:disk 91% full", "ERROR:boom"], got
    print("All checks passed! On to lesson 16.")
