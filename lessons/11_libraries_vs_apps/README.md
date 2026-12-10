# Lesson 11: Libraries vs applications

The golden rule:

> **Libraries emit logs. Applications configure logging.**

The application owner decides levels, formats and destinations. A library that calls
`basicConfig()`, adds a StreamHandler or sets levels is taking that decision away from them.

## What a library should do

```python
# mylib/__init__.py
import logging
logging.getLogger(__name__).addHandler(logging.NullHandler())

# mylib/client.py
import logging
logger = logging.getLogger(__name__)          # "mylib.client", a child of "mylib"

def fetch(url):
    logger.debug("GET %s", url)
```

- Use `getLogger(__name__)` in every module, so users can tune `mylib` or `mylib.client`.
- Add a `NullHandler` to the top-level package logger. Without it, if the application has
  configured *nothing*, Python's `lastResort` handler prints your WARNINGs to stderr. The
  `NullHandler` means "a handler exists, so stay quiet". Once the app configures logging,
  records still propagate to the app's root handlers as normal.
- Never call `basicConfig`, `dictConfig`, `addHandler` (except NullHandler), or `setLevel` at import time.
- Never log *and* raise for the same error: raise, and let the caller decide whether to log.
  (Logging *at DEBUG* about what you are doing is fine.)
- Never use `print()` for diagnostics.
- Document your logger names.

## What an application should do

- Configure logging **once**, in the entry point (`main()`), before doing real work.
- Tame noisy libraries by name:
  ```python
  logging.getLogger("urllib3").setLevel(logging.WARNING)
  logging.getLogger("botocore").setLevel(logging.WARNING)
  ```
- Use `logging.captureWarnings(True)` to send `warnings.warn(...)` messages into the `py.warnings` logger.
- Install `sys.excepthook` so that uncaught exceptions are logged too (see the example).

## Finding out which loggers exist

```python
sorted(logging.root.manager.loggerDict)       # every logger (and placeholder) created so far
```
This is very handy for "where is this noise coming from?".

## Pitfalls
- A library adds a StreamHandler, and the app's root also has one: duplicate lines.
- A library sets its own logger to DEBUG: the app's logs flood. (Users can override it, but they shouldn't have to.)
- `print()` in a library: it can't be silenced or redirected.

## What you should now know
- [ ] Why libraries add only a NullHandler, and what it actually does
- [ ] How an application quiets third-party loggers
- [ ] How to route `warnings` and uncaught exceptions into logging

**Next:** [Lesson 12: Testing logs](../12_testing_logs/README.md)
