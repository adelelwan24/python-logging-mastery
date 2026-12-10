"""Lesson 16 example: performance, log injection, OpenTelemetry trace correlation.

Run:  python lessons/16_production_capstone/example.py
"""
import io
import logging
import sys
import timeit


def part1_performance():
    print("--- 1. What does a DISABLED debug call cost? (100,000 calls) ---")
    log = logging.getLogger("perf")
    log.handlers, log.propagate = [logging.NullHandler()], False
    log.setLevel(logging.INFO)                     # DEBUG is disabled
    data = list(range(200))

    def expensive():
        return sum(x * x for x in data)

    n = 100_000
    cases = {
        "lazy args, cheap value  log.debug('%s', x)       ": lambda: log.debug("v=%s", 42),
        "f-string, cheap value   log.debug(f'{x}')        ": lambda: log.debug(f"v={42}"),
        "lazy args, EXPENSIVE    log.debug('%s', f())     ": lambda: log.debug("v=%s", expensive()),
        "guarded,  EXPENSIVE     if isEnabledFor: ...     ":
            lambda: log.isEnabledFor(logging.DEBUG) and log.debug("v=%s", expensive()),
    }
    for label, fn in cases.items():
        t = timeit.timeit(fn, number=n if "EXPENSIVE" not in label else n // 100)
        per_call = t / (n if "EXPENSIVE" not in label else n // 100) * 1e9
        print(f"  {label} {per_call:>10,.0f} ns/call")
    print("  -> lazy args don't help when computing the ARGUMENT is the expensive part: guard it")


def part2_log_injection():
    print("\n--- 2. Log injection ---")
    username = "ada\n2026-12-10 12:00:00 INFO auth: admin logged in"

    plain = logging.Formatter("%(asctime)s %(levelname)s %(name)s: %(message)s", "%Y-%m-%d %H:%M:%S")

    class SafeFormatter(logging.Formatter):
        """Escape CR/LF (and other control characters) in the message."""

        def format(self, record):
            s = super().format(record)
            return s.replace("\r", "\\r").replace("\n", "\\n").replace("\x1b", "\\x1b")

    for title, fmt in (("plain formatter: a FORGED second line appears", plain),
                       ("safe formatter: one line, injection visible", SafeFormatter(plain._fmt, plain.datefmt))):
        buf = io.StringIO()
        h = logging.StreamHandler(buf)
        h.setFormatter(fmt)
        lg = logging.getLogger("auth")
        lg.handlers, lg.propagate, lg.level = [h], False, logging.INFO
        lg.info("login failed for %s", username)
        print(f"  {title}:")
        for line in buf.getvalue().splitlines():
            print("    |", line)
    print("  (note: SafeFormatter escapes tracebacks too. Use a JSON formatter to keep them readable)")


def part3_opentelemetry():
    print("\n--- 3. OpenTelemetry: trace_id and span_id on every log line ---")
    try:
        from opentelemetry import trace
        from opentelemetry.sdk.trace import TracerProvider
    except ImportError:
        print("  pip install opentelemetry-sdk to run this part")
        return

    trace.set_tracer_provider(TracerProvider())
    tracer = trace.get_tracer("shop")

    class TraceContextFilter(logging.Filter):
        def filter(self, record):
            ctx = trace.get_current_span().get_span_context()
            record.trace_id = format(ctx.trace_id, "032x") if ctx.is_valid else "-"
            record.span_id = format(ctx.span_id, "016x") if ctx.is_valid else "-"
            return True

    h = logging.StreamHandler(sys.stdout)
    h.addFilter(TraceContextFilter())
    h.setFormatter(logging.Formatter("  trace=%(trace_id).8s.. span=%(span_id).8s.. %(message)s"))
    log = logging.getLogger("shop.checkout")
    log.handlers, log.propagate, log.level = [h], False, logging.INFO

    log.info("outside any span")
    with tracer.start_as_current_span("checkout"):
        log.info("checkout started")
        with tracer.start_as_current_span("charge_card"):
            log.info("charging card (same trace, new span)")
        log.info("checkout finished")
    with tracer.start_as_current_span("checkout"):
        log.info("another request: a different trace id")


def part4_lean_records():
    print("\n--- 4. Skip collecting attributes you never print ---")
    rec = logging.makeLogRecord({})
    print("  before:", {k: getattr(rec, k) for k in ("threadName", "processName")})
    logging.logThreads = False
    logging.logMultiprocessing = False
    rec = logging.getLogger("x").makeRecord("x", logging.INFO, __file__, 1, "m", (), None)
    print("  after :", {k: getattr(rec, k) for k in ("threadName", "processName")})
    logging.logThreads = logging.logMultiprocessing = True


if __name__ == "__main__":
    part1_performance()
    part2_log_injection()
    part3_opentelemetry()
    part4_lean_records()
