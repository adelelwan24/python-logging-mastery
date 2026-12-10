# Lesson 14: Concurrency: threads, processes, asyncio and queues

## Threads: already safe

Every `Handler` has a lock around `emit()`, so lines from different threads never interleave
**within a single process**. Use `%(threadName)s` in your format, plus context vars (lesson 10).

What you *do* need to worry about is **blocking**: if a handler is slow (network, a slow disk,
SMTP), every thread that logs waits for it.

## QueueHandler + QueueListener: non-blocking logging

```
 your threads ──▶ QueueHandler ──▶ queue.Queue ──▶ QueueListener thread ──▶ real handlers
                  (just puts the                    (does the slow I/O)       (file, HTTP, ...)
                   record on a queue: fast)
```

```python
q = queue.Queue(-1)
listener = QueueListener(q, file_handler, http_handler, respect_handler_level=True)
logging.getLogger().addHandler(QueueHandler(q))
listener.start()
...
listener.stop()           # flushes the queue. Do it at shutdown (atexit, finally)!
```

- `respect_handler_level=True` makes the listener honour each target handler's level. **Always set it.**
- `QueueHandler.prepare()` formats the message **before** queueing and clears `args` and
  `exc_info` (the traceback is turned into text in `exc_text`). This avoids pickling problems
  and changing objects. Your `extra` fields are kept.
- Python 3.12+ supports this directly in `dictConfig`:
  ```python
  "handlers": {"q": {"class": "logging.handlers.QueueHandler",
                     "handlers": ["file", "http"], "respect_handler_level": True}}
  ```
  This creates the listener for you. **You still have to start and stop it**:
  `listener = logging.getHandlerByName("q").listener; listener.start()`, and `listener.stop()` at exit.

## Multiprocessing: one writer

Several processes writing to the same file corrupts lines and breaks rotation (lesson 08).
The fix is the same queue pattern, using a `multiprocessing.Queue`:

```
 worker process ──QueueHandler──┐
 worker process ──QueueHandler──┼──▶ multiprocessing.Queue ──▶ QueueListener (main process) ──▶ file
 worker process ──QueueHandler──┘
```

**Windows and macOS use the `spawn` start method:** child processes start from scratch and do
*not* inherit the parent's logging configuration. Every worker must configure its own
logging (just a QueueHandler) in its **initializer** or at the top of its target function. On
Linux the default (`fork`, changing to `forkserver` in 3.14) can copy handlers and locks
into children: still use the queue pattern, so the behaviour is the same everywhere.

Always guard the entry point with `if __name__ == "__main__":`, which `spawn` requires.

## asyncio

- Logging calls are synchronous. A slow handler **blocks the event loop** and every task in it.
  Put a `QueueHandler` in front of anything slower than a local stream or file.
- `%(taskName)s` (3.12+) shows the current task's name.
- Context vars follow tasks automatically (lesson 10).
- Turn on asyncio's own debug logging with `asyncio.run(main(), debug=True)` (logger `asyncio`):
  it reports slow callbacks and coroutines that were never awaited.

## Pitfalls
- Forgetting `listener.stop()`: the last records are lost.
- `with multiprocessing.Pool() as pool:` calls `terminate()` on exit and kills workers before
  their queued records are flushed, so lines **silently go missing**. Use `pool.close(); pool.join()`.
- Configuring logging in the parent only, under `spawn`: the workers' logs vanish (or go to `lastResort`).
- Passing unpicklable objects in `extra=` across a process queue.
- `QueueListener` without `respect_handler_level=True`: target handler levels are ignored.

## What you should now know
- [ ] Why logging is thread-safe but can still block
- [ ] How to set up QueueHandler and QueueListener, including the 3.12 dictConfig form
- [ ] How to log safely from many processes, especially on Windows
- [ ] How to keep logging from blocking an asyncio event loop

**Next:** [Lesson 15: Third-party tools](../15_third_party/README.md)
