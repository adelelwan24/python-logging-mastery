# Lesson 16: Production mastery and the capstone

This lesson collects what separates "it logs" from "it logs well in production".
Then you see all 16 lessons combined in one small application.

## 1. Performance

| Technique | Why |
|-----------|-----|
| Lazy `%s` args, never f-strings (lesson 04) | The string is built only if a handler emits it |
| `if logger.isEnabledFor(logging.DEBUG):` around *expensive argument computation* | Arguments are evaluated before the call, even when DEBUG is off |
| Logger levels as the first gate | A disabled call costs about 100 ns. A filtered-out handler still paid for the LogRecord |
| `QueueHandler` in front of slow I/O (lesson 14) | Request threads and event loops don't wait for disks or networks |
| `logging.logThreads = False`, `logProcesses = False`, `logMultiprocessing = False` (and `logAsyncioTasks = False` in 3.12+) | Skip collecting attributes you never print |
| Sampling or rate-limiting very noisy logs (lesson 07) | Log volume is money |
| Don't log in tight loops. Log aggregates instead (`"processed %d rows in %.1fs"`) | Aggregates are cheaper *and* more useful |

## 2. Security

- **Never log secrets**: passwords, tokens, API keys, session cookies, full card numbers.
  Redact with a filter (lesson 07) or processor (lesson 15) *and* test it (lesson 12).
- **PII** (emails, names, addresses, IPs) may be regulated (GDPR and others). Log IDs instead of
  personal data, and know your retention period.
- **Log injection / forging**: user input containing `\n` can create fake log lines:
  ```
  username = "ada\n2026-12-10 12:00:00 INFO admin logged in"
  ```
  Defences: JSON logs (`json.dumps` escapes newlines), or a formatter that escapes `\r` and `\n`
  in the message. Also beware of terminal escape codes (`\x1b[...`) in console logs.
- **Logs are sensitive data**: restrict access to log files and dashboards.
- Never `eval` or format a *user-supplied string as the template* (lesson 04).

## 3. Reliability

- Logging must never crash the app. Handlers call `handleError()`, which prints a traceback to
  stderr while `logging.raiseExceptions` is True (the default; set it False in production
  to stay silent).
- Flush on exit: `logging.shutdown()` runs at exit, but **not** after `os._exit()` or a hard kill.
  Stop QueueListeners in a `finally` or an `atexit` handler.
- In containers, log to **stdout** and let the platform collect it ("twelve-factor"). Don't rotate files inside containers.
- Log uncaught exceptions: `sys.excepthook`, `threading.excepthook`, and the asyncio loop's
  exception handler (lesson 11).

## 4. Observability: correlating logs with traces

Logs answer "what happened", metrics answer "how much", traces answer "where did time go".
Joining them by **trace_id** turns three tools into one story.

With OpenTelemetry, add the current span's IDs to every record:
```python
from opentelemetry import trace

class TraceContextFilter(logging.Filter):
    def filter(self, record):
        ctx = trace.get_current_span().get_span_context()
        record.trace_id = format(ctx.trace_id, "032x") if ctx.is_valid else "-"
        record.span_id = format(ctx.span_id, "016x") if ctx.is_valid else "-"
        return True
```
The `opentelemetry-instrumentation-logging` package does this automatically
(`LoggingInstrumentor().instrument()`). The OTel logs SDK can also *export* log records over
OTLP next to the traces.

## 5. What to log: a checklist

- Startup: version, config summary (no secrets!), environment
- Every incoming request or job: start/finish, duration, outcome. One line per request is often enough.
- Every call to an external system that fails or retries
- State changes that matter to the business ("order shipped")
- Every caught-and-handled error at WARNING, every unhandled error at ERROR with a traceback
- Shutdown

And what not to log: secrets, huge payloads, successful health checks, the same error 10,000
times (aggregate or rate-limit it).

## 6. The capstone: `capstone/order_service`

A small order-processing CLI that uses everything in this course:

| Feature | Lesson |
|---------|--------|
| `getLogger(__name__)` in every module, configuration only in `__main__` | 03, 11 |
| `dictConfig` built from environment variables (`LOG_LEVEL`, `LOG_FORMAT`) | 09 |
| Text output for development, JSON for production | 06, 13 |
| A request ID via contextvars on every line, plus the trace ID from OpenTelemetry spans | 10, 16 |
| A redaction filter on the handlers | 07 |
| A QueueHandler/QueueListener so worker threads never block | 14 |
| An `excepthook` for uncaught errors | 11 |
| Tests with `caplog` for messages, context and redaction | 12 |

```bash
cd lessons/16_production_capstone/capstone
python -m order_service                       # pretty text logs
LOG_FORMAT=json python -m order_service       # JSON lines   (Windows cmd: set LOG_FORMAT=json)
LOG_LEVEL=DEBUG python -m order_service
pytest tests -v
```

### Capstone challenges (on your own)
1. Add an `errors.log` RotatingFileHandler that receives only ERROR and above, behind the queue.
2. Add a `duration_ms` field to the "order processed" line and find the slowest order with `jq`.
3. Use lesson 08's `LastNOnError` so that DEBUG context is written only for failed orders.
4. Port the logging setup to structlog with `ProcessorFormatter` (lesson 15), keeping the tests green.

## What you should now know
- [ ] How to keep logging cheap, safe and reliable in production
- [ ] How to correlate logs with traces
- [ ] How all the pieces fit together in a real application

**You've finished the course.** Go back to the [roadmap](../../README.md) and tick the last box.
