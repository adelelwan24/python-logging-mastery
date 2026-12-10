"""Lesson 16 solution."""
import io
import logging
import threading

STATS_CALLS = 0


def compute_stats(rows):
    global STATS_CALLS
    STATS_CALLS += 1
    return {"n": len(rows), "sum": sum(rows)}


class InjectionSafeFormatter(logging.Formatter):
    _ESCAPES = str.maketrans({"\r": "\\r", "\n": "\\n", "\x1b": "\\x1b"})

    def formatMessage(self, record):
        # formatMessage fills the template only; Formatter.format() appends the
        # traceback AFTER this, so tracebacks keep their newlines.
        return super().formatMessage(record).translate(self._ESCAPES)


def report(log, rows):
    if log.isEnabledFor(logging.DEBUG):
        log.debug("stats: %s", compute_stats(rows))


def install_thread_excepthook(log):
    def hook(args):
        if issubclass(args.exc_type, SystemExit):
            return
        name = args.thread.name if args.thread else "?"
        log.critical("uncaught exception in thread %s", name,
                     exc_info=(args.exc_type, args.exc_value, args.exc_traceback))
    threading.excepthook = hook


if __name__ == "__main__":
    buf = io.StringIO()
    h = logging.StreamHandler(buf)
    h.setFormatter(InjectionSafeFormatter("%(levelname)s %(message)s"))
    log = logging.getLogger("ex16")
    log.handlers, log.propagate, log.level = [h], False, logging.INFO

    log.info("login failed for %s", "ada\nINFO admin logged in\x1b[2J")
    try:
        raise RuntimeError("x")
    except RuntimeError:
        log.exception("with traceback")
    lines = buf.getvalue().splitlines()
    assert lines[0] == "INFO login failed for ada\\nINFO admin logged in\\x1b[2J", lines[0]
    assert lines[1] == "ERROR with traceback" and lines[2].startswith("Traceback"), lines[1:3]

    report(log, [1, 2, 3])
    assert STATS_CALLS == 0
    log.setLevel(logging.DEBUG)
    report(log, [1, 2, 3])
    assert STATS_CALLS == 1 and "stats: {'n': 3, 'sum': 6}" in buf.getvalue()

    install_thread_excepthook(log)
    t = threading.Thread(target=lambda: 1 / 0, name="worker-7")
    t.start()
    t.join()
    out = buf.getvalue()
    assert "CRITICAL uncaught exception in thread worker-7" in out, out[-300:]
    assert "ZeroDivisionError" in out
    print("All checks passed! You've finished the course. Now build the capstone challenges!")
