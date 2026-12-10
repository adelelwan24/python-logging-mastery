"""Lesson 15 example (part A): structlog.

Run:  python lessons/15_third_party/example.py
      python lessons/15_third_party/example_loguru.py      (part B)
"""
import logging
import sys
import uuid

import structlog


def part1_defaults():
    print("--- 1. Out of the box: an event name plus key/value pairs ---")
    structlog.reset_defaults()
    structlog.configure(processors=[
        structlog.processors.add_log_level,
        structlog.processors.TimeStamper(fmt="%H:%M:%S"),
        structlog.dev.ConsoleRenderer(colors=False),
    ])
    log = structlog.get_logger()
    log.info("order_placed", order_id=42, amount=19.99)
    log.warning("stock_low", sku="PEN-1", left=3)


def add_service(logger, method_name, event_dict):
    """A processor: add a static field to every event."""
    event_dict["service"] = "shop"
    return event_dict


def drop_healthchecks(logger, method_name, event_dict):
    """A processor can also drop events."""
    if event_dict.get("path") == "/health":
        raise structlog.DropEvent
    return event_dict


def part2_json_pipeline():
    print("\n--- 2. A production pipeline: JSON, custom processors ---")
    structlog.reset_defaults()
    structlog.configure(processors=[
        structlog.contextvars.merge_contextvars,
        structlog.processors.add_log_level,
        structlog.processors.TimeStamper(fmt="iso", utc=True),
        add_service,
        drop_healthchecks,
        structlog.processors.format_exc_info,      # exc_info=True becomes an "exception" string
        structlog.processors.JSONRenderer(sort_keys=True),
    ])
    log = structlog.get_logger()
    log.info("request", path="/orders", status=200)
    log.info("request", path="/health", status=200)       # dropped
    try:
        1 / 0
    except ZeroDivisionError:
        log.error("calc_failed", exc_info=True)


def part3_binding_and_contextvars():
    print("\n--- 3. bind() and contextvars ---")
    log = structlog.get_logger().bind(user_id=7)
    log.info("cart_viewed")
    log.bind(cart_size=3).info("checkout_started")

    structlog.contextvars.bind_contextvars(request_id=uuid.uuid4().hex[:8])
    structlog.get_logger().info("anywhere_in_the_request")    # request_id comes along
    structlog.contextvars.clear_contextvars()


def part4_stdlib_integration():
    print("\n--- 4. structlog + stdlib: ONE format for your logs AND library logs ---")
    structlog.reset_defaults()
    shared = [
        structlog.contextvars.merge_contextvars,
        structlog.stdlib.add_log_level,
        structlog.stdlib.add_logger_name,
        structlog.processors.TimeStamper(fmt="iso", utc=True),
    ]
    structlog.configure(
        processors=shared + [structlog.stdlib.ProcessorFormatter.wrap_for_formatter],
        logger_factory=structlog.stdlib.LoggerFactory(),
        wrapper_class=structlog.stdlib.BoundLogger,
    )
    formatter = structlog.stdlib.ProcessorFormatter(
        foreign_pre_chain=shared,                  # applied to plain stdlib records
        processors=[
            structlog.stdlib.ProcessorFormatter.remove_processors_meta,
            structlog.processors.JSONRenderer(),
        ],
    )
    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(formatter)
    root = logging.getLogger()
    root.handlers = [handler]
    root.setLevel(logging.INFO)

    structlog.get_logger("shop.api").info("from_structlog", order_id=1)
    logging.getLogger("some.library").warning("from plain stdlib logging")
    print("  (both lines above went through the same stdlib handler and renderer)")


if __name__ == "__main__":
    part1_defaults()
    part2_json_pipeline()
    part3_binding_and_contextvars()
    part4_stdlib_integration()
