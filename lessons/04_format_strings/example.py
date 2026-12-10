"""Lesson 04 example: LogRecord attributes, lazy args, exceptions, stacklevel.

Run:  python lessons/04_format_strings/example.py
"""
import logging
import sys

logging.basicConfig(
    level=logging.DEBUG,
    stream=sys.stdout,
    format="%(asctime)s.%(msecs)03d %(levelname)-7s [%(name)s %(funcName)s:%(lineno)d] %(message)s",
    datefmt="%H:%M:%S",
)
logger = logging.getLogger("demo")


class Expensive:
    """Counts how often __str__ runs, so we can watch lazy formatting happen."""
    calls = 0

    def __str__(self):
        Expensive.calls += 1
        return "<expensive object>"


def lazy_vs_eager():
    obj = Expensive()
    logger.setLevel(logging.INFO)               # DEBUG is now disabled
    logger.debug("lazy: %s", obj)               # __str__ is NOT called
    print("after lazy call   ->", Expensive.calls, "__str__ calls")
    logger.debug(f"eager: {obj}")               # __str__ IS called, the result is thrown away
    print("after f-string    ->", Expensive.calls, "__str__ calls")
    logger.setLevel(logging.NOTSET)


def exceptions():
    try:
        {}["missing"]
    except KeyError:
        logger.exception("lookup failed (ERROR + traceback)")
    try:
        int("abc")
    except ValueError as exc:
        logger.error("BAD: traceback lost: %s", exc)
        logger.warning("level WARNING, with traceback", exc_info=True)


def log_helper(msg):
    """A helper function. stacklevel=2 makes the record point at our CALLER."""
    logger.info("[helper] %s", msg, stacklevel=2)


def caller():
    log_helper("look at funcName/lineno: it says 'caller', not 'log_helper'")


def who_called_me():
    logger.debug("call stack follows", stack_info=True)


def inspect_record():
    captured = []

    class Capture(logging.Handler):
        def emit(self, record):
            captured.append(record)

    h = Capture()
    logger.addHandler(h)
    logger.info("order %s cost %.2f", 42, 9.5)
    logger.removeHandler(h)
    r = captured[0]
    print("record.msg       :", repr(r.msg))
    print("record.args      :", r.args)
    print("record.getMessage():", repr(r.getMessage()))
    print("record.module/lineno:", r.module, r.lineno)


if __name__ == "__main__":
    print("--- 1. Lazy vs eager formatting ---")
    lazy_vs_eager()
    print("\n--- 2. Logging exceptions ---")
    exceptions()
    print("\n--- 3. stacklevel ---")
    caller()
    print("\n--- 4. stack_info ---")
    who_called_me()
    print("\n--- 5. Looking inside a LogRecord ---")
    inspect_record()
