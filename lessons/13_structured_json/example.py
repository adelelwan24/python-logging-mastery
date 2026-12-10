"""Lesson 13 example: JSON logs, extra fields, exceptions, and text-vs-JSON switching.

Run:  python lessons/13_structured_json/example.py
      set LOG_FORMAT=text && python lessons/13_structured_json/example.py     (Windows cmd)
      LOG_FORMAT=text python lessons/13_structured_json/example.py            (bash)
"""
import json
import logging
import logging.config
import os
import uuid
from datetime import date
from decimal import Decimal

from jsonlog import JsonFormatter


def configure():
    fmt = os.getenv("LOG_FORMAT", "json")
    logging.config.dictConfig({
        "version": 1,
        "disable_existing_loggers": False,
        "formatters": {
            "json": {"()": JsonFormatter,
                     "static": {"service": "shop", "env": os.getenv("APP_ENV", "dev")}},
            "text": {"format": "%(asctime)s %(levelname)-7s %(name)s: %(message)s"},
        },
        "handlers": {"out": {"class": "logging.StreamHandler", "stream": "ext://sys.stdout",
                             "formatter": fmt}},
        "root": {"level": "INFO", "handlers": ["out"]},
    })


if __name__ == "__main__":
    configure()
    log = logging.getLogger("shop.orders")

    print("--- 1. A plain message ---")
    log.info("service started")

    print("\n--- 2. Fields go in extra=, not in the text ---")
    log.info("order placed", extra={"event": "order.placed", "order_id": 42,
                                    "amount": Decimal("19.99"), "items": ["pen", "ink"]})

    print("\n--- 3. Non-JSON types are made safe with default=str ---")
    log.info("odd types", extra={"when": date(2026, 12, 10), "uid": uuid.UUID(int=7)})

    print("\n--- 4. Exceptions become one escaped string ---")
    try:
        1 / 0
    except ZeroDivisionError:
        log.exception("charge failed", extra={"event": "payment.failed", "order_id": 42})

    print("\n--- 5. Each line parses as JSON (what the aggregator does) ---")
    import io
    buf = io.StringIO()
    h = logging.StreamHandler(buf)
    h.setFormatter(JsonFormatter())
    log.addHandler(h)
    log.warning("low stock", extra={"sku": "PEN-1", "left": 3})
    log.removeHandler(h)
    parsed = json.loads(buf.getvalue())
    print("parsed:", parsed)
    print("query-able field: parsed['left'] =", parsed["left"])
