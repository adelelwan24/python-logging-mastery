# Lesson 02: `logging.basicConfig()`

`basicConfig()` sets up the **root logger** in one call: one handler, one format, one level.
It is perfect for scripts and small tools.

```python
logging.basicConfig(
    level=logging.DEBUG,                                  # threshold for the root logger
    format="%(asctime)s %(levelname)-8s %(name)s: %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",                          # how %(asctime)s looks
    filename="app.log",                                   # omit to log to stderr
    filemode="a",                                         # "w" truncates on each run
    encoding="utf-8",                                     # for file output
)
```

## The most useful parameters

| Parameter | Meaning |
|-----------|---------|
| `level` | Root threshold. An int or a name such as `"INFO"`. |
| `format` | Template made of `%(attribute)s` placeholders (full list in lesson 04). |
| `datefmt` | `time.strftime` format for `%(asctime)s`. |
| `style` | `"%"` (default), `"{"` or `"$"`: which placeholder syntax `format` uses. |
| `filename` / `filemode` / `encoding` | Log to a file instead of stderr. |
| `stream` | Log to a stream, for example `sys.stdout`. Cannot be combined with `filename`. |
| `handlers` | A list of ready-made handlers (lesson 05). Cannot be combined with `filename`/`stream`. |
| `force` | Remove existing root handlers first (Python 3.8+). |

## The trap: it only works once

`basicConfig()` **does nothing if the root logger already has handlers**. That happens when:

- you call it twice (the second call is silently ignored)
- you called `logging.info()` before it (the module-level helpers call `basicConfig()` for you)
- an imported library configured logging at import time (bad library!)

The fix is `force=True`, which removes and closes the existing root handlers first.

```python
logging.warning("oops, this auto-configures the root")
logging.basicConfig(level=logging.DEBUG, format="%(levelname)s %(message)s")  # ignored!
logging.basicConfig(level=logging.DEBUG, format="%(levelname)s %(message)s", force=True)  # works
```

## When basicConfig is not enough
- You want console *and* file output with different levels: use handlers (lesson 05).
- You want different settings per module: use named loggers (lesson 03).
- You want the configuration in a file: use dictConfig (lesson 09).

## Pitfalls
- Calling `basicConfig()` inside a library: never do this (lesson 11).
- Calling it at import time of a module: call it once, in your entry point (`if __name__ == "__main__":`).

## What you should now know
- [ ] How to set level, format, date format and output target with one call
- [ ] Why a second `basicConfig()` call is ignored, and how `force=True` fixes it
- [ ] Where configuration belongs: the program's entry point

**Next:** [Lesson 03: Named loggers](../03_named_loggers/README.md)
