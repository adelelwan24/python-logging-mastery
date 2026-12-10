"""Lesson 15 solution."""
import io
import json

import structlog
from loguru import logger

PROD = True
SECRET_KEYS = {"password", "token", "card"}


def redact(logger, method_name, event_dict):
    for key in SECRET_KEYS & event_dict.keys():
        event_dict[key] = "***"
    return event_dict


def drop_debug_in_prod(logger, method_name, event_dict):
    if PROD and method_name == "debug":
        raise structlog.DropEvent
    return event_dict


PROCESSORS = [
    drop_debug_in_prod,      # drop first: no point redacting an event we throw away
    redact,
    structlog.processors.JSONRenderer(sort_keys=True),
]


def collect_warnings(messages):
    def sink(message):
        record = message.record
        messages.append(f"{record['level'].name}:{record['message']}")
    return logger.add(sink, level="WARNING")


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
    logger.info("fine")
    logger.warning("disk {}% full", 91)
    logger.error("boom")
    logger.remove(sink_id)
    assert got == ["WARNING:disk 91% full", "ERROR:boom"], got
    print("All checks passed! On to lesson 16.")
