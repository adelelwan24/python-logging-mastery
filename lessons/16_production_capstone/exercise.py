"""Lesson 16 exercise: production hardening.

1. `InjectionSafeFormatter`: escape "\\r", "\\n" and the ESC character "\\x1b" in the
   *message only*, so a forged line can't appear. Tracebacks must still be multi-line and readable.
   Hint: override formatMessage(record), which fills in the template but does not add the traceback.

2. `report(log, rows)`: logs "stats: %s" at DEBUG with compute_stats(rows), but must NOT
   call compute_stats at all when DEBUG is disabled.

3. `install_thread_excepthook(log)`: make uncaught exceptions in threads get logged at
   CRITICAL with the traceback, as "uncaught exception in thread <name>".
   Hint: threading.excepthook receives an `args` object with exc_type, exc_value,
   exc_traceback and thread.

Run:  python lessons/16_production_capstone/exercise.py
"""
import io
import logging
import threading

STATS_CALLS = 0


def compute_stats(rows):
    global STATS_CALLS
    STATS_CALLS += 1
    return {"n": len(rows), "sum": sum(rows)}


class InjectionSafeFormatter(logging.Formatter):
    pass  # TODO


def report(log, rows):
    log.debug("stats: %s", compute_stats(rows))  # TODO: guard the expensive call


def install_thread_excepthook(log):
    pass  # TODO


# ---------------------------------------------------------------- self-check
if __name__ == "__main__":
    buf = io.StringIO()
    h = logging.StreamHandler(buf)
    h.setFormatter(InjectionSafeFormatter("%(levelname)s %(message)s"))
    log = logging.getLogger("ex16")
    log.handlers, log.propagate, log.level = [h], False, logging.INFO

    # 1. injection
    log.info("login failed for %s", "ada\nINFO admin logged in\x1b[2J")
    try:
        raise RuntimeError("x")
    except RuntimeError:
        log.exception("with traceback")
    lines = buf.getvalue().splitlines()
    assert lines[0] == "INFO login failed for ada\\nINFO admin logged in\\x1b[2J", lines[0]
    assert lines[1] == "ERROR with traceback" and lines[2].startswith("Traceback"), lines[1:3]

    # 2. guarded expensive argument
    report(log, [1, 2, 3])
    assert STATS_CALLS == 0, "compute_stats ran although DEBUG is disabled"
    log.setLevel(logging.DEBUG)
    report(log, [1, 2, 3])
    assert STATS_CALLS == 1 and "stats: {'n': 3, 'sum': 6}" in buf.getvalue()

    # 3. thread excepthook
    install_thread_excepthook(log)
    t = threading.Thread(target=lambda: 1 / 0, name="worker-7")
    t.start()
    t.join()
    out = buf.getvalue()
    assert "CRITICAL uncaught exception in thread worker-7" in out, out[-300:]
    assert "ZeroDivisionError" in out
    print("All checks passed! You've finished the course. Now build the capstone challenges!")
