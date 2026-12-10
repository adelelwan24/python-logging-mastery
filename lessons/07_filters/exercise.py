"""Lesson 07 exercise: three filters.

1. `CardNumberRedactor`: replace any 16-digit card number (digits may be grouped
   with spaces or dashes, like 4111-1111-1111-1111) with its last 4 digits: "****1111".
   It must work when the card number arrives via args, e.g. log.info("paid with %s", card).

2. `RateLimitFilter(max_repeats)`: let each distinct message TEMPLATE (record.msg)
   through at most `max_repeats` times; drop the rest.

3. `add_service_name(record)`: a plain FUNCTION used as a filter that sets
   record.service = "checkout" and keeps the record.

Attach all three to the HANDLER in `build_logger()` (not to the logger).

Run:  python lessons/07_filters/exercise.py
"""
import io
import logging
import re


class CardNumberRedactor(logging.Filter):
    PATTERN = re.compile(r"\b(?:\d[ -]?){12}(\d{4})\b")

    def filter(self, record):
        return True  # TODO


class RateLimitFilter(logging.Filter):
    def __init__(self, max_repeats):
        super().__init__()
        self.max_repeats = max_repeats
        self.seen = {}

    def filter(self, record):
        return True  # TODO


def add_service_name(record):
    return True  # TODO


def build_logger(stream):
    handler = logging.StreamHandler(stream)
    handler.setFormatter(logging.Formatter("%(service)s %(message)s"))
    # TODO: add the three filters to the handler
    logger = logging.getLogger("checkout.payments")
    logger.handlers = [handler]
    logger.propagate = False
    logger.setLevel(logging.INFO)
    return logger


# ---------------------------------------------------------------- self-check
if __name__ == "__main__":
    stream = io.StringIO()
    log = build_logger(stream)
    log.info("paid with %s", "4111-1111-1111-1234")
    log.info("card 5500 0000 0000 0004 declined")
    for i in range(5):
        log.warning("retrying gateway (attempt %d)", i)

    expected = [
        "checkout paid with ****1234",
        "checkout card ****0004 declined",
        "checkout retrying gateway (attempt 0)",
        "checkout retrying gateway (attempt 1)",
    ]
    got = stream.getvalue().splitlines()
    assert got == expected, f"\nexpected: {expected}\ngot:      {got}"
    print("All checks passed! On to lesson 08.")
