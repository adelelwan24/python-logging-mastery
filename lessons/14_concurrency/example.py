"""Lesson 14 example: slow handler vs queue, multiprocessing with spawn, asyncio.

Run:  python lessons/14_concurrency/example.py
"""
import asyncio
import logging
import logging.handlers
import multiprocessing as mp
import os
import queue
import sys
import threading
import time


class SlowHandler(logging.StreamHandler):
    """Pretends to be a slow network handler: 50 ms per record."""

    def emit(self, record):
        time.sleep(0.05)
        super().emit(record)


def fresh_root(*handlers):
    root = logging.getLogger()
    for h in list(root.handlers):
        root.removeHandler(h)
    for h in handlers:
        root.addHandler(h)
    root.setLevel(logging.INFO)


# ------------------------------------------------------------------ 1. threads
def part1_threads():
    print("--- 1. Threads + a SLOW handler, directly vs through a queue ---")
    fmt = logging.Formatter("  %(threadName)-9s %(message)s")
    slow = SlowHandler(sys.stdout)
    slow.setFormatter(fmt)

    def work():
        for i in range(3):
            logging.getLogger("worker").info("step %d", i)

    def timed(label):
        threads = [threading.Thread(target=work, name=f"T{i}") for i in range(3)]
        start = time.perf_counter()
        for t in threads:
            t.start()
        for t in threads:
            t.join()
        print(f"  -> {label}: the workers spent {time.perf_counter() - start:.2f}s")

    fresh_root(slow)
    timed("direct (the threads waited for the slow handler)")

    q = queue.Queue(-1)
    listener = logging.handlers.QueueListener(q, slow, respect_handler_level=True)
    fresh_root(logging.handlers.QueueHandler(q))
    listener.start()
    timed("queued (the threads only put records on a queue)")
    listener.stop()          # waits until the queue is drained
    print("  (the listener drained the queue in the background)")


# ------------------------------------------------------------- 2. processes
def worker_init(log_queue):
    """Runs in each child process. Under spawn, the child starts with NO logging config."""
    root = logging.getLogger()
    root.handlers = [logging.handlers.QueueHandler(log_queue)]
    root.setLevel(logging.INFO)


def worker_task(n):
    log = logging.getLogger("job")
    log.info("pid %d squaring %d", os.getpid(), n)
    if n == 3:
        try:
            raise ValueError("3 is unlucky")
        except ValueError:
            log.exception("job %d failed", n)
    return n * n


def part2_processes():
    print("\n--- 2. multiprocessing: workers -> mp queue -> ONE listener -> handler ---")
    ctx = mp.get_context("spawn")       # what Windows always uses; we force it everywhere
    log_queue = ctx.Queue(-1)
    out = logging.StreamHandler(sys.stdout)
    out.setFormatter(logging.Formatter("  %(processName)-18s %(levelname)-5s %(message)s"))
    listener = logging.handlers.QueueListener(log_queue, out, respect_handler_level=True)
    listener.start()
    try:
        pool = ctx.Pool(2, initializer=worker_init, initargs=(log_queue,))
        results = pool.map(worker_task, range(5))
        pool.close()      # graceful: let workers flush their log queues...
        pool.join()       # ...`with Pool()` would call terminate() and could lose records
        print("  results:", results)
    finally:
        listener.stop()


# ------------------------------------------------------- 3. dictConfig (3.12+)
def part3_dictconfig_queue():
    print("\n--- 3. QueueHandler in dictConfig (Python 3.12+) ---")
    if sys.version_info < (3, 12):
        print("  needs Python 3.12+; skipping")
        return
    import logging.config
    logging.config.dictConfig({
        "version": 1,
        "disable_existing_loggers": False,
        "formatters": {"plain": {"format": "  via queue: %(message)s"}},
        "handlers": {
            "console": {"class": "logging.StreamHandler", "stream": "ext://sys.stdout",
                        "formatter": "plain"},
            "q": {"class": "logging.handlers.QueueHandler", "handlers": ["console"],
                  "respect_handler_level": True},
        },
        "root": {"level": "INFO", "handlers": ["q"]},
    })
    listener = logging.getHandlerByName("q").listener   # created by dictConfig...
    listener.start()                                     # ...but YOU start it
    logging.getLogger("cfg").info("the listener was created by dictConfig")
    listener.stop()


# ----------------------------------------------------------------- 4. asyncio
async def part4_asyncio():
    print("\n--- 4. asyncio: a slow handler blocks the loop; a queue does not ---")
    out = SlowHandler(sys.stdout)
    out.setFormatter(logging.Formatter("  %(taskName)-7s %(message)s"))

    async def watchdog(stop):
        """Wakes up every 5 ms and records the longest time the loop made it wait."""
        worst = 0.0
        last = time.perf_counter()
        while not stop.is_set():
            await asyncio.sleep(0.005)
            now = time.perf_counter()
            worst = max(worst, now - last)
            last = now
        return worst

    async def chatty():
        for i in range(4):
            logging.getLogger("aio").info("event %d", i)
            await asyncio.sleep(0.02)

    async def measure(label):
        stop = asyncio.Event()
        w = asyncio.create_task(watchdog(stop), name="watchdog")
        await asyncio.create_task(chatty(), name="chatty")
        stop.set()
        print(f"  -> {label}: longest event-loop stall {await w * 1000:.0f} ms")

    fresh_root(out)
    await measure("direct (the loop was blocked while logging)")
    q = queue.Queue(-1)
    listener = logging.handlers.QueueListener(q, out, respect_handler_level=True)
    fresh_root(logging.handlers.QueueHandler(q))
    listener.start()
    await measure("queued (the loop kept running)")
    print("  (on Windows, ~15 ms is just the timer resolution of asyncio.sleep)")
    listener.stop()


if __name__ == "__main__":      # REQUIRED for multiprocessing with spawn
    part1_threads()
    part2_processes()
    part3_dictconfig_queue()
    fresh_root()
    asyncio.run(part4_asyncio())
