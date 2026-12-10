"""Lesson 07 solution."""
import io
import logging
import re


class CardNumberRedactor(logging.Filter):
    PATTERN = re.compile(r"\b(?:\d[ -]?){12}(\d{4})\b")

    def filter(self, record):
        message = record.getMessage()
        redacted = self.PATTERN.sub(r"****\1", message)
        if redacted != message:
            record.msg, record.args = redacted, ()
        return True


class RateLimitFilter(logging.Filter):
    def __init__(self, max_repeats):
        super().__init__()
        self.max_repeats = max_repeats
        self.seen = {}

    def filter(self, record):
        count = self.seen.get(record.msg, 0) + 1
        self.seen[record.msg] = count
        return count <= self.max_repeats


def add_service_name(record):
    record.service = "checkout"
    return True


def build_logger(stream):
    handler = logging.StreamHandler(stream)
    handler.setFormatter(logging.Formatter("%(service)s %(message)s"))
    # Order matters a little: rate-limit before redaction so that the
    # template (record.msg) is still the original one.
    handler.addFilter(RateLimitFilter(max_repeats=2))
    handler.addFilter(CardNumberRedactor())
    handler.addFilter(add_service_name)
    logger = logging.getLogger("checkout.payments")
    logger.handlers = [handler]
    logger.propagate = False
    logger.setLevel(logging.INFO)
    return logger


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
