# Lesson 07: Filters: decide, and enrich

A filter can do two jobs:
1. **Decide**: return a false value to drop the record, or a true value to keep it.
2. **Enrich or modify**: add attributes to the record (or change it) before it is formatted.

## Three ways to write a filter

```python
# 1. The built-in name filter: keeps records from "app.db" and its children only
logging.Filter("app.db")

# 2. A class with a filter() method
class OnlyErrors(logging.Filter):
    def filter(self, record):
        return record.levelno >= logging.ERROR

# 3. Any callable (Python 3.2+)
handler.addFilter(lambda record: "healthcheck" not in record.getMessage())
```

Since Python 3.12, `filter()` may also **return a LogRecord**. That record (often a modified
copy) is used in place of the original *from then on*. This is the clean way to change a record
without affecting other handlers.

## Logger filters vs handler filters

| Attached to | Runs | Affects |
|-------------|------|---------|
| `logger.addFilter(f)` | only for records logged **directly on that logger**. Records propagating up from child loggers skip it! | all of that logger's handlers |
| `handler.addFilter(f)` | for every record that reaches the handler, including propagated ones | only that handler |

**Rule of thumb: attach filters to handlers.** A filter on the root *logger* does NOT see
records from `logging.getLogger("app.x")`. This surprises nearly everyone.

## Common real-world filters

- **Context injection**: add `hostname`, `env`, `request_id` to every record, so formats can use them
- **Redaction**: mask passwords, tokens, card numbers before they reach disk
- **Level ranges**: send only INFO and WARNING to stdout, and ERROR+ to stderr
- **Noise suppression**: drop health-check logs, or rate-limit repeated messages

## Pitfalls
- A filter that raises an exception: logging reports the error and keeps going, but you lose the record.
- Changing `record.msg` while leaving `record.args`: keep them consistent, or set `args = ()`
  after you pre-format the message.
- A redaction filter attached to a *logger* misses propagated records. Attach it to the handlers.

## What you should now know
- [ ] The three ways to write a filter, and the 3.12 "return a record" form
- [ ] Why handler filters are usually the right choice
- [ ] How to inject context and redact secrets with filters

**Next:** [Lesson 08: Rotating and special handlers](../08_rotating_and_more/README.md)
