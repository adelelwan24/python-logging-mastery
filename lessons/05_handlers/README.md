# Lesson 05: Handlers: where logs go

A **handler** takes a LogRecord and sends it somewhere: the console, a file, a socket, an email.
One logger can have many handlers, and **each handler has its own level, formatter and filters**.

```
                 ┌─▶ StreamHandler(stdout)  level=INFO     fmt="%(levelname)s %(message)s"
logger (DEBUG) ──┤
                 └─▶ FileHandler("app.log") level=DEBUG    fmt="%(asctime)s %(name)s ..."
```

## The pipeline, precisely

1. `logger.info(...)`: is INFO >= the logger's **effective level**? If not, stop (this is very cheap).
2. A LogRecord is created. The **logger's filters** run (lesson 07).
3. For each handler on this logger, then on each ancestor while `propagate` is True:
   - is the record's level >= the **handler's level**? If not, skip this handler.
   - the **handler's filters** run
   - the handler's **formatter** turns the record into text, and the handler writes it

The logger level is a cheap global gate. The handler levels route records to different targets.

## Building it by hand

```python
logger = logging.getLogger()          # configure the ROOT so every module's logger benefits
logger.setLevel(logging.DEBUG)        # the gate: let everything through to the handlers

console = logging.StreamHandler(sys.stdout)
console.setLevel(logging.INFO)
console.setFormatter(logging.Formatter("%(levelname)s %(message)s"))

file = logging.FileHandler("app.log", encoding="utf-8")
file.setLevel(logging.DEBUG)
file.setFormatter(logging.Formatter("%(asctime)s %(name)s %(levelname)s %(message)s"))

logger.addHandler(console)
logger.addHandler(file)
```

`basicConfig(handlers=[console, file], level=logging.DEBUG)` does the same thing in one call.

## Common built-in handlers

| Handler | Module | Target |
|---------|--------|--------|
| `StreamHandler` | `logging` | `sys.stderr` (default) or any stream |
| `FileHandler` | `logging` | a file (`mode="a"` by default; `delay=True` opens it on the first record) |
| `NullHandler` | `logging` | nowhere (for libraries, lesson 11) |
| `RotatingFileHandler`, `TimedRotatingFileHandler` | `logging.handlers` | size- or time-rotated files (lesson 08) |
| `QueueHandler` / `QueueListener` | `logging.handlers` | a queue (lesson 14) |
| `SysLogHandler`, `SMTPHandler`, `HTTPHandler`, `SocketHandler`, `MemoryHandler` | `logging.handlers` | lesson 08 |

## Writing your own handler

Subclass `logging.Handler` and implement `emit(record)`:

```python
class ListHandler(logging.Handler):
    def __init__(self):
        super().__init__()
        self.lines = []
    def emit(self, record):
        try:
            self.lines.append(self.format(record))   # self.format uses the attached formatter
        except Exception:
            self.handleError(record)                 # never let logging crash the app
```

## Cleaning up

Handlers hold resources (open files, sockets). `logging.shutdown()` flushes and closes them all.
Python registers it with `atexit`, so it runs automatically at a normal exit. Call
`handler.close()` yourself when you remove a handler while the program is running.

## Pitfalls
- The logger level is higher than the handler level, so the handler never sees DEBUG.
  The **logger** is the first gate.
- Adding handlers inside a function that runs many times gives duplicate output. Configure once.
- `StreamHandler()` with no argument writes to **stderr**.

## What you should now know
- [ ] The order of checks: logger level, logger filters, handler level, handler filters, formatter
- [ ] How to send different levels to different destinations
- [ ] How to write a custom handler with `emit()` and `handleError()`

**Next:** [Lesson 06: Formatters](../06_formatters/README.md)
