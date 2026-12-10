# Lesson 04: Messages, LogRecords and exceptions

## Every call creates a LogRecord

`logger.info("user %s logged in", "ada")` creates a `logging.LogRecord` object holding:

| Attribute | Format placeholder | Example |
|-----------|-------------------|---------|
| `name` | `%(name)s` | `shop.payments` |
| `levelname` / `levelno` | `%(levelname)s` / `%(levelno)d` | `INFO` / `20` |
| `msg` + `args` | (combined into `%(message)s`) | `"user %s logged in"`, `("ada",)` |
| `asctime` | `%(asctime)s` | `2026-12-10 14:03:22,511` |
| `created` | `%(created)f` | `1781100202.511` (Unix time) |
| `msecs` | `%(msecs)03d` | `511` |
| `relativeCreated` | `%(relativeCreated)d` | ms since logging was loaded |
| `pathname` / `filename` / `module` | `%(filename)s` | `payments.py` |
| `funcName` / `lineno` | `%(funcName)s:%(lineno)d` | `charge:42` |
| `process` / `processName` | `%(process)d` | `12345` |
| `thread` / `threadName` | `%(threadName)s` | `MainThread` |
| `taskName` (3.12+) | `%(taskName)s` | asyncio task name |
| `exc_info` / `exc_text` | (added after the message) | traceback |

Formatters (lesson 06) turn the record into text. Handlers (lesson 05) send that text somewhere.

## Lazy formatting: pass arguments, don't pre-format

```python
logger.debug("result: %s", expensive_repr(obj))   # GOOD-ish: the string is built only if DEBUG is enabled...
logger.debug(f"result: {expensive_repr(obj)}")     # BAD: the f-string is ALWAYS built
```

With `%s` args, the final string is created **only if a handler actually emits the record**.
Note that `expensive_repr(obj)` above is still *called*, because Python evaluates arguments
before calling `debug()`. Pass the object itself (`"%s", obj`) so that `__str__` runs lazily, or
guard really expensive work with `if logger.isEnabledFor(logging.DEBUG):` (lesson 16).

There are other benefits too. Log aggregators can group all messages that share the same
template (`"user %s logged in"`), and a bad argument does not crash your program: logging
reports the error instead of raising it.

The message template always uses `%` style, even if your *formatter* uses `{` style.

## Logging exceptions

```python
try:
    1 / 0
except ZeroDivisionError:
    logger.exception("division failed")          # level ERROR + full traceback
    logger.error("division failed", exc_info=True)  # same thing, written out
    logger.warning("retrying", exc_info=True)    # any level can carry a traceback
```

- `logger.exception()` must be called **inside an `except` block**.
- `stack_info=True` adds the *current call stack* (useful without an exception: "who called me?").
- `stacklevel=2` reports the *caller's* file and line. Use it in logging helper functions.

## Pitfalls
- `logger.error(e)` or `logger.error(str(e))` throws away the traceback. Use `logger.exception(...)`.
- `logger.info("a", "b")` raises a formatting error at emit time: there is no `%s` for `"b"`.
- Don't pass user input as the *template*: `logger.info(user_text)` breaks if it contains `%`.
  Write `logger.info("%s", user_text)` instead.

## What you should now know
- [ ] What a LogRecord carries and how placeholders map to its attributes
- [ ] Why `%s`-style arguments beat f-strings in log calls
- [ ] How to log exceptions with a full traceback, and what `stack_info` and `stacklevel` do

**Next:** [Lesson 05: Handlers](../05_handlers/README.md)
