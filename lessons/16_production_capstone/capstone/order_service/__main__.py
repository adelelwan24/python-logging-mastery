"""Entry point: the ONLY place where logging is configured.

    python -m order_service [--level DEBUG] [--format json]
    (or set the LOG_LEVEL / LOG_FORMAT environment variables)
"""
import argparse
import logging
import sys

from .logging_setup import setup_logging, stop_logging
from .service import Order, run_batch

logger = logging.getLogger("order_service")

DEMO_ORDERS = [
    Order(1, "PEN", 2, "4111 1111 1111 0001"),     # ok
    Order(2, "INK", 9, "4111 1111 1111 0001"),     # out of stock
    Order(3, "PEN", 1, "4111-1111-1111-0002"),     # declined
    Order(4, "PEN", 1, "4111111111110003"),        # retries, then ok
    Order(5, "XYZ", 1, "4111111111110001"),        # unknown sku: unexpected error with traceback
    Order(6, "PAD", 1, "4111111111110001"),        # out of stock
]


def main(argv=None):
    parser = argparse.ArgumentParser(prog="order_service")
    parser.add_argument("--level", help="log level (default: $LOG_LEVEL or INFO)")
    parser.add_argument("--format", choices=["text", "json"], help="default: $LOG_FORMAT or text")
    args = parser.parse_args(argv)

    setup_logging(level=args.level, fmt=args.format)
    try:
        _setup_tracing()
        logger.info("service starting", extra={"python": sys.version.split()[0]})
        run_batch(DEMO_ORDERS)      # order 5 fails on purpose, to show an ERROR with traceback
        logger.info("service stopping")
        return 0
    finally:
        stop_logging()


def _setup_tracing():
    try:
        from opentelemetry import trace
        from opentelemetry.sdk.trace import TracerProvider
    except ImportError:
        logger.info("opentelemetry-sdk not installed; trace_id will be '-'")
        return
    trace.set_tracer_provider(TracerProvider())


if __name__ == "__main__":
    sys.exit(main())
