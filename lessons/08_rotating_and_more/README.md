# Lesson 08: Rotating files and the `logging.handlers` toolbox

## Why rotate?

A `FileHandler` grows forever until the disk fills up. Rotating handlers start a new file
when a size or time limit is reached, and keep only N old files.

### By size: `RotatingFileHandler`

```python
from logging.handlers import RotatingFileHandler
h = RotatingFileHandler("app.log", maxBytes=5_000_000, backupCount=5, encoding="utf-8")
# app.log, app.log.1 ... app.log.5   (app.log.5 is the oldest and is deleted next)
```
`maxBytes=0` means "never rotate".

### By time: `TimedRotatingFileHandler`

```python
from logging.handlers import TimedRotatingFileHandler
h = TimedRotatingFileHandler("app.log", when="midnight", backupCount=14, utc=True, encoding="utf-8")
# app.log, app.log.2026-12-09, app.log.2026-12-08, ...
```
`when` can be `"S"`, `"M"`, `"H"`, `"D"`, `"midnight"` or `"W0"`–`"W6"` (a weekday), combined with `interval`.

### Customising rotated file names
Set `handler.namer` (a function that builds the rotated file name) and `handler.rotator`
(a function that moves the file, for example to gzip it). See the example.

## Windows and multi-process warning

Rotation renames the file. On **Windows**, renaming a file that another process has open fails
(`PermissionError`). And on **any OS**, several processes writing to and rotating the *same* file
will corrupt or lose lines. Solutions:
- one log file per process (put the PID in the file name), or
- send all records to a single writer process (`QueueHandler`, lesson 14), or
- log to stdout and let the platform collect it (containers, systemd), or
- use `WatchedFileHandler` (Unix only) together with an external `logrotate`.

## Other handlers worth knowing

| Handler | Use |
|---------|-----|
| `MemoryHandler(capacity, flushLevel, target)` | Buffers records and flushes them to `target` when full or when a record of `flushLevel` arrives. Great for "show the 100 DEBUG lines *before* the error". |
| `SMTPHandler` | Emails ERRORs (throttle it, or you will flood your inbox). |
| `SysLogHandler` | Sends to the local or remote syslog. |
| `HTTPHandler` | Sends to an HTTP endpoint (blocking! wrap it in a QueueHandler). |
| `SocketHandler` / `DatagramHandler` | Pickled records over TCP or UDP to a log server. |
| `QueueHandler` / `QueueListener` | Non-blocking logging (lesson 14). |
| `WatchedFileHandler` | Reopens the file if an external tool rotated it (Unix). |

**Network handlers block the thread that logs.** A slow SMTP or HTTP server makes your
request handler slow too. In production, put them behind a `QueueHandler`.

## What you should now know
- [ ] How to rotate by size and by time, and how to customise the rotated names
- [ ] Why rotation and multiple processes don't mix
- [ ] What `MemoryHandler` is for, and why network handlers need a queue

**Next:** [Lesson 09: dictConfig](../09_dictconfig/README.md)
