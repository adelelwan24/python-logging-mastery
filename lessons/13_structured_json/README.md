# Lesson 13: Structured (JSON) logging

Text logs are written for humans. In production, logs are read by **machines first**:
Elasticsearch/Kibana, Grafana Loki, Datadog, CloudWatch, Splunk. They want **one JSON object per line**:

```json
{"ts":"2026-12-10T14:03:22.511Z","level":"ERROR","logger":"shop.payments","msg":"charge failed","order_id":42,"request_id":"9f1c2e7a","exc":"Traceback ..."}
```

With fields instead of text you can query `level:ERROR AND order_id:42`, build dashboards
from `duration_ms`, and alert on counts. You no longer need regexes over free text.

## Writing a JSON formatter (no dependencies)

The core idea is a Formatter whose `format()` builds a dict and returns `json.dumps(dict)`.
The tricky part is **extra fields**: anything passed with `extra=` becomes a record attribute,
mixed in with the ~20 built-in ones. Find them by comparing against a blank record:

```python
RESERVED = set(vars(logging.LogRecord("", 0, "", 0, "", (), None))) | {"message", "asctime"}
extras = {k: v for k, v in vars(record).items() if k not in RESERVED}
```

The example builds a complete formatter in about 40 lines: UTC timestamps, extras, exceptions,
safe serialization of non-JSON values (`default=str`), and configurable field names.

## Designing the schema

| Field | Why |
|-------|-----|
| `ts` (ISO 8601, UTC) | Sortable and has no timezone ambiguity |
| `level` | Filtering and alerting |
| `logger` | Which component |
| `msg` | The *formatted* message, for humans |
| `event` *(optional)* | A stable machine name such as `payment.failed` that never changes even when the wording does |
| context: `request_id`, `user_id`, `trace_id` | Correlation (lesson 10) |
| `exc` | Traceback as a single string |
| `service`, `env`, `version`, `host` | Added once, on every line |

Tips:
- **Keep keys stable and flat-ish.** Aggregators index every new key; a key with random names (`{user_123: ...}`) blows up the index.
- Use the **same type** for a key everywhere (`order_id` always an int). Mixed types break indexing in Elasticsearch.
- Put variable data in fields, not in the message: `logger.info("order shipped", extra={"order_id": 42})`.
- Pretty text for local development, JSON in production: choose the formatter from config or an environment variable.

## Libraries

`python-json-logger` (`pythonjsonlogger.json.JsonFormatter`) is a popular ready-made formatter.
`structlog` (lesson 15) is built around structured events. Writing your own (as here) is
fine, and it teaches you exactly what they do.

## Pitfalls
- `json.dumps` fails on datetimes, Decimals, UUIDs and so on. Always pass `default=str`.
- Multi-line tracebacks inside a JSON string are fine: `json.dumps` escapes the newlines.
- Logging huge objects (an entire request body) costs money. Log ids and sizes instead.
- A reserved name in `extra` raises `KeyError` (lesson 10).

## What you should now know
- [ ] Why machines want JSON lines, and what a good schema looks like
- [ ] How to find `extra` fields on a record and serialize them safely
- [ ] How to switch between human and JSON output by configuration

**Next:** [Lesson 14: Concurrency](../14_concurrency/README.md)
