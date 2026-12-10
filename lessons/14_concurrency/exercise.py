"""Lesson 14 exercise: safe logging from a process pool (works on Windows).

Four worker processes each log 25 lines. All of them must end up, intact, in ONE file,
written by ONE process.

Implement:
  1. `start_listener(log_queue, log_path)`: create a FileHandler (mode "w", utf-8) with
     format "%(processName)s|%(levelname)s|%(message)s", wrap it in a QueueListener
     (respect_handler_level=True), start it and return it.
  2. `configure_worker(log_queue)`: runs in each CHILD process. Make the root logger
     send everything at INFO+ to a QueueHandler, and nothing else.

Run:  python lessons/14_concurrency/exercise.py
"""
import logging
import logging.handlers  # noqa: F401
import multiprocessing as mp
from pathlib import Path

LOG_PATH = Path(__file__).parent / "logs" / "exercise.log"


def start_listener(log_queue, log_path):
    return None  # TODO


def configure_worker(log_queue):
    pass  # TODO


def work(worker_no):
    log = logging.getLogger("work")
    for i in range(25):
        log.info("worker %d line %02d", worker_no, i)
    log.debug("debug lines must not appear in the file")
    return worker_no


# ---------------------------------------------------------------- self-check
if __name__ == "__main__":
    LOG_PATH.parent.mkdir(exist_ok=True)
    ctx = mp.get_context("spawn")
    q = ctx.Queue(-1)
    listener = start_listener(q, LOG_PATH)
    assert listener is not None, "start_listener must return the QueueListener"
    try:
        pool = ctx.Pool(4, initializer=configure_worker, initargs=(q,))
        pool.map(work, range(4))
        pool.close()   # NOT `with Pool(...)`: its exit calls terminate(), which kills
        pool.join()    # workers before their queued log records are flushed
    finally:
        listener.stop()
        for h in listener.handlers:
            h.close()

    lines = LOG_PATH.read_text(encoding="utf-8").splitlines()
    assert len(lines) == 100, f"expected 100 lines, got {len(lines)}"
    assert all(line.count("|") == 2 and "|INFO|worker " in line for line in lines), lines[:3]
    assert all(line.startswith("SpawnPoolWorker-") for line in lines), "processName missing"
    for w in range(4):
        assert sum(f"worker {w} line" in line for line in lines) == 25
    print("All checks passed! On to lesson 15.")
