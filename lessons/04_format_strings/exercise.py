"""Lesson 04 exercise: fix the bad logging calls.

Each function below logs in a bad way. Fix every TODO so that:
  - messages use lazy %-style arguments (no f-strings, no str concatenation)
  - exceptions are logged WITH a traceback, at ERROR level
  - user-supplied text is never used as the message template
Also fill in FORMAT so lines look like:  ERROR payments.py:<line> charge_card - <message>

Run:  python lessons/04_format_strings/exercise.py
"""
import io
import logging

FORMAT = "%(message)s"  # TODO: "<levelname> <filename>:<lineno> <funcName> - <message>"

stream = io.StringIO()
handler = logging.StreamHandler(stream)
handler.setFormatter(logging.Formatter(FORMAT))
logger = logging.getLogger("payments")
logger.addHandler(handler)
logger.setLevel(logging.DEBUG)
logger.propagate = False


def charge_card(order_id, amount):
    try:
        raise ConnectionError("gateway timeout")
    except ConnectionError as e:
        logger.error("charge failed for order " + str(order_id) + ": " + str(e))  # TODO


def log_search(user_query):
    logger.info(user_query)  # TODO: user text must not be the template


def log_total(total):
    logger.debug(f"total is {total}")  # TODO


# ---------------------------------------------------------------- self-check
if __name__ == "__main__":

    captured = []

    class Capture(logging.Handler):
        def emit(self, record):
            captured.append(record)

    logger.addHandler(Capture())
    charge_card(7, 10.0)
    log_search("100% cotton")
    log_total(19.99)

    rec_charge, rec_search, rec_total = captured
    assert rec_charge.levelno == logging.ERROR, "charge_card should log at ERROR"
    assert rec_charge.exc_info, "charge_card should include the traceback (logger.exception)"
    assert rec_charge.args, "charge_card: pass order_id as an argument, not by concatenation"
    assert rec_search.msg == "%s" and rec_search.args == ("100% cotton",), "log_search: use '%s'"
    assert rec_total.args == (19.99,), "log_total: use a %-style argument"

    first_line = stream.getvalue().splitlines()[0]
    line_no = rec_charge.lineno
    assert first_line.startswith(f"ERROR exercise.py:{line_no} charge_card - "), first_line
    print("All checks passed! On to lesson 05.")
