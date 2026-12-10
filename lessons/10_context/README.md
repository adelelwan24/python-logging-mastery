# Lesson 10: Context: `extra`, LoggerAdapter, contextvars and request IDs

A line like `"payment failed"` is useless when 500 requests run at the same time.
You need **context**: which request, which user, which order. Here are four tools, from
simplest to most powerful.

## 1. `extra=`: per call

```python
logger.info("payment failed", extra={"order_id": 42, "user": "ada"})
# format: "%(message)s order=%(order_id)s user=%(user)s"
```
The keys become **attributes on the LogRecord**. You can't use names that already exist
(`message`, `asctime`, `name`, `lineno` and so on): that raises `KeyError`.
Formats that use `%(order_id)s` break on records without it, so use `defaults=` (lesson 06),
a filter that sets a default, or a JSON formatter that includes extras only when present (lesson 13).

## 2. `LoggerAdapter`: per object

```python
class Order:
    def __init__(self, order_id):
        self.log = logging.LoggerAdapter(logger, {"order_id": order_id})
    def ship(self):
        self.log.info("shipped")          # order_id is attached automatically
```

Before 3.13, the adapter's `extra` **replaces** the per-call `extra`. Since 3.13 you can pass
`merge_extra=True` to merge them. Subclass and override `process()` to change how the message
and context are combined.

## 3. `contextvars` + a filter: per request or task (the production pattern)

```python
request_id: ContextVar[str] = ContextVar("request_id", default="-")

class RequestIdFilter(logging.Filter):
    def filter(self, record):
        record.request_id = request_id.get()
        return True

# in your web middleware:
token = request_id.set(uuid4().hex[:8])
try:
    handle(request)      # every log line, in every module, gets the request_id
finally:
    request_id.reset(token)
```

A `ContextVar` is isolated **per thread and per asyncio task**, so concurrent requests never mix
up their IDs. No code in between has to pass the ID along. This is what "correlation ID" or
"trace ID" means in practice.

## 4. `logging.setLogRecordFactory`: global

Replace the factory that creates *every* LogRecord, so attributes exist even on records from
third-party libraries, without attaching filters anywhere:

```python
old_factory = logging.getLogRecordFactory()
def factory(*args, **kwargs):
    record = old_factory(*args, **kwargs)
    record.request_id = request_id.get()
    return record
logging.setLogRecordFactory(factory)
```
Always **chain** to the previous factory: other code may have installed one too.

## Which to use?

| Situation | Tool |
|-----------|------|
| One-off detail on one line | `extra=` |
| Everything an object logs should carry its ID | `LoggerAdapter` |
| Everything during a request or job should carry its ID | `ContextVar` + filter (or record factory) |

## Pitfalls
- `threading.local` does **not** work with asyncio (all tasks share one thread). Use `contextvars`.
- Forgetting `reset(token)`: the ID leaks into the next piece of work on that thread.
- A filter attached to a *logger* misses propagated records (lesson 07). Attach it to handlers,
  or use the record factory.

## What you should now know
- [ ] How `extra=` maps to record attributes, and its reserved-name limits
- [ ] When to use a LoggerAdapter
- [ ] How contextvars give every log line a request ID, even in async code

**Next:** [Lesson 11: Libraries vs apps](../11_libraries_vs_apps/README.md)
