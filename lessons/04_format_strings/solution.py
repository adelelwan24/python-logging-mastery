"""Lesson 04 solution."""
import io
import logging

FORMAT = "%(levelname)s %(filename)s:%(lineno)d %(funcName)s - %(message)s"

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
    except ConnectionError:
        logger.exception("charge failed for order %s", order_id)


def log_search(user_query):
    logger.info("%s", user_query)


def log_total(total):
    logger.debug("total is %s", total)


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
    assert rec_charge.levelno == logging.ERROR
    assert rec_charge.exc_info
    assert rec_charge.args
    assert rec_search.msg == "%s" and rec_search.args == ("100% cotton",)
    assert rec_total.args == (19.99,)

    first_line = stream.getvalue().splitlines()[0]
    line_no = rec_charge.lineno
    assert first_line.startswith(f"ERROR solution.py:{line_no} charge_card - "), first_line
    print("All checks passed! On to lesson 05.")
