# Lesson 15: Third-party tools: structlog and loguru

You now know the standard library deeply, and that is exactly what you need to judge these tools.
Both of them can work *with* stdlib logging. That matters, because your dependencies still use it.

```bash
pip install structlog loguru
```

## structlog: structured logging as a pipeline

```python
import structlog
log = structlog.get_logger()
log.info("order_placed", order_id=42, amount=19.99)     # an EVENT name plus key/value pairs
```

Key ideas:
- **Events, not messages**: the first argument is a stable event name, and everything else is a key/value pair.
- **Processors**: every call builds an `event_dict`, which passes through a list of functions
  `(logger, method_name, event_dict) -> event_dict`. The last one, the *renderer*, turns it into output.
  Adding a timestamp, the level, context, redaction or JSON output: each is one processor.
  Raise `structlog.DropEvent` to drop the event.
- **Binding**: `log = log.bind(user_id=7)` returns a new logger that carries that context.
- **contextvars**: `structlog.contextvars.bind_contextvars(request_id=...)` together with the
  `merge_contextvars` processor. This is lesson 10's pattern, built in.
- **Dev vs prod**: `ConsoleRenderer()` gives pretty, colored output; `JSONRenderer()` gives JSON lines.

### structlog + stdlib (the setup you want in real apps)

Route structlog *through* stdlib handlers, and render stdlib records from libraries with the
same processors, so that **all** output looks the same:

```
structlog.get_logger().info(...) ─┐
                                  ├─▶ stdlib Logger ─▶ Handler with ProcessorFormatter ─▶ one format
logging.getLogger("urllib3")... ──┘     (foreign_pre_chain adds the timestamp/level to stdlib records)
```
See `example.py`, part 4.

## loguru: batteries included and zero configuration

```python
from loguru import logger
logger.info("order {} placed", 42)          # {}-style formatting
```

Key ideas:
- **One global logger** and no hierarchy. You `logger.add(sink, ...)` destinations ("sinks"):
  a file path, a stream, a function or a stdlib Handler.
- `logger.remove()` removes the default stderr sink.
- Files: `rotation="10 MB"`, `retention="7 days"`, `compression="zip"`. All built in.
- `serialize=True` writes JSON. `enqueue=True` makes the sink safe across processes and non-blocking.
- `logger.bind(user="ada")` adds context into `record["extra"]`. `logger.contextualize(...)` uses contextvars.
- `@logger.catch` logs any exception with a rich traceback.
- `logger.opt(lazy=True)`, `opt(exception=...)`, `opt(depth=...)` for fine control.

### loguru + stdlib
Libraries log through stdlib, so send them into loguru with an `InterceptHandler` (see `example_loguru.py`).

## When to use what?

| | stdlib `logging` | structlog | loguru |
|---|---|---|---|
| Dependencies | none | 1 | 1 |
| Structured data | DIY (lesson 13) | first-class | `serialize=True`, `bind` |
| Library code | **the only right choice** | no (users would need structlog) | no |
| Per-module levels | logger tree | via stdlib | filters per sink |
| Learning curve | steepest | medium | gentlest |
| Best for | libraries; apps that want zero dependencies | services that ship logs to an aggregator | scripts, CLIs, small services |

**Libraries must always use stdlib `logging`** (lesson 11). Applications can choose freely,
but should integrate with stdlib so that library logs aren't lost.

## What you should now know
- [ ] How structlog's processor pipeline works, and how to write a processor
- [ ] How to unify stdlib and structlog output with `ProcessorFormatter`
- [ ] loguru's sinks, rotation, `bind` and `serialize`, and how to intercept stdlib logs
- [ ] When each tool is the right choice

**Next:** [Lesson 16: Production and capstone](../16_production_capstone/README.md)
