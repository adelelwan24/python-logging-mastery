# Lesson 09: `dictConfig`: configuration as data

Wiring handlers by hand (lesson 05) gets messy. `logging.config.dictConfig` describes the
whole setup as a dictionary, which you can keep in YAML, JSON or TOML, change per environment,
and review like any other config.

```python
import logging.config

LOGGING = {
    "version": 1,                              # required, always 1
    "disable_existing_loggers": False,         # IMPORTANT, see below
    "formatters": {
        "simple":   {"format": "%(levelname)s %(name)s: %(message)s"},
        "detailed": {"format": "%(asctime)s %(levelname)s %(name)s:%(lineno)d %(message)s"},
    },
    "filters": {
        "ctx": {"()": "myapp.logutil.ContextFilter", "env": "prod"},   # "()" = a factory to call
    },
    "handlers": {
        "console": {"class": "logging.StreamHandler", "formatter": "simple",
                    "level": "INFO", "stream": "ext://sys.stdout"},
        "file": {"class": "logging.handlers.RotatingFileHandler", "formatter": "detailed",
                 "filename": "app.log", "maxBytes": 1_000_000, "backupCount": 3,
                 "encoding": "utf-8", "filters": ["ctx"]},
    },
    "loggers": {
        "myapp.db": {"level": "DEBUG"},                       # more detail for one subsystem
        "urllib3":  {"level": "WARNING"},                     # quiet a noisy library
    },
    "root": {"level": "INFO", "handlers": ["console", "file"]},
}
logging.config.dictConfig(LOGGING)
```

## The special keys

| Syntax | Meaning |
|--------|---------|
| `"class": "pkg.Class"` | Handler class (keys that the config schema doesn't know are passed to its constructor) |
| `"()": "pkg.factory"` | Call this to build the object. Works for formatters, filters and handlers. Other keys become keyword arguments. |
| `"ext://sys.stdout"` | Import an external Python object |
| `"cfg://handlers.file"` | Refer to another value in this config dict (for example a shared setting). Note: a `MemoryHandler`'s `target` takes a handler *name* instead |
| `".": {"attr": value}` | Set attributes on the built object afterwards |
| `"propagate": False` | On a logger |
| `"incremental": True` | Only change levels on existing loggers and handlers; build nothing new |

## `disable_existing_loggers`: the classic trap

The default is **`True`**. This **disables every logger that already exists** (created at import
time with `getLogger(__name__)`) unless the config names it or one of its ancestors. Your
modules' logs silently disappear. Almost always set it to **`False`**.

## Config in a file

```python
import yaml, logging.config                    # pip install pyyaml
with open("logging.yaml") as f:
    logging.config.dictConfig(yaml.safe_load(f))
```
JSON works the same way with the standard `json` module. `fileConfig()` (INI format) is older
and less powerful. Prefer `dictConfig`.

## Per-environment configs

A common pattern is to keep one base dict and override bits from environment variables:

```python
LOGGING["root"]["level"] = os.getenv("LOG_LEVEL", "INFO")
```

## Pitfalls
- Forgetting `"version": 1` gives a `ValueError`.
- `disable_existing_loggers` left at its default (see above).
- Calling `dictConfig` in many places: call it **once**, at startup.
- A typo in a class path raises `ValueError: Unable to configure handler ...` and the *cause*
  is chained underneath. Read the whole traceback.

## What you should now know
- [ ] How to describe formatters, filters, handlers, loggers and root in a dict
- [ ] What `()`, `ext://` and `cfg://` do
- [ ] Why `disable_existing_loggers: False` matters
- [ ] How to load the config from YAML or JSON

**Next:** [Lesson 10: Context](../10_context/README.md)
