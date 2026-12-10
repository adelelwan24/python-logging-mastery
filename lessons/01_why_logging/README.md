# Lesson 01: Why logging?

## The problem with `print()`

`print()` is fine for a five-line script, but in a real program it falls short:

| Need | `print()` | `logging` |
|------|-----------|-----------|
| Turn debug output off in production without deleting code | No | Yes, change one level |
| Know *when* and *where* a message came from | Only if you type it in by hand | Timestamp, module, line number, thread: all automatic |
| Send output to a file, syslog or a log service | No | Yes, by adding a handler |
| Tell "something is broken" apart from "just FYI" | No | Yes, with levels |
| Keep a library from spamming its users | No | Yes, the user of the library decides |

## The five levels

Every log message has a **level**. Higher numbers are more serious.

| Level      | Value | Use it for |
|------------|------:|-------------|
| `DEBUG`    | 10 | Detailed diagnostics, useful only while hunting a bug |
| `INFO`     | 20 | Normal milestones: "server started", "order 42 shipped" |
| `WARNING`  | 30 | Something unexpected happened, but the program still works: "disk 90% full", "retrying" |
| `ERROR`    | 40 | An operation failed: "could not save order 42" |
| `CRITICAL` | 50 | The whole program may be unable to continue |

A logger has a **threshold level**. Messages *below* the threshold are thrown away cheaply.

## The root logger and its surprising default

If you call `logging.warning("hi")` directly, you use the **root logger**. Out of the box:

- its level is **WARNING**, so `logging.info(...)` and `logging.debug(...)` print **nothing**
- output goes to **stderr** (not stdout) with the format `LEVEL:loggername:message`

This catches nearly everyone the first time: "why doesn't my `logging.info` show up?"

> Under the hood: the module-level helpers (`logging.info()`, `logging.warning()` and so on)
> quietly call `logging.basicConfig()` the first time, if the root has no handlers yet.
> If you call methods on a logger object instead, and no handler exists anywhere, Python
> falls back to `logging.lastResort`: it writes WARNING and above to stderr as the bare message.

## Pitfalls
- `logging.info()` "doesn't work": the default level is WARNING.
- Log output is on **stderr**, so `python app.py > out.txt` will not capture it. Use `2>&1` or a file handler.

## What you should now know
- [ ] Why logging beats print for anything that is not throwaway code
- [ ] The five levels, their numeric values and when to use each
- [ ] That the root logger defaults to WARNING

**Next:** [Lesson 02: basicConfig](../02_basicconfig/README.md)
