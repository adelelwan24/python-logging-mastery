"""Lesson 14 solution."""
import logging
import logging.handlers
import multiprocessing as mp
from pathlib import Path

LOG_PATH = Path(__file__).parent / "logs" / "solution.log"


def start_listener(log_queue, log_path):
    fh = logging.FileHandler(log_path, mode="w", encoding="utf-8")
    fh.setFormatter(logging.Formatter("%(processName)s|%(levelname)s|%(message)s"))
    listener = logging.handlers.QueueListener(log_queue, fh, respect_handler_level=True)
    listener.start()
    return listener


def configure_worker(log_queue):
    root = logging.getLogger()
    for h in list(root.handlers):        # under fork there may be inherited handlers
        root.removeHandler(h)
    root.addHandler(logging.handlers.QueueHandler(log_queue))
    root.setLevel(logging.INFO)


def work(worker_no):
    log = logging.getLogger("work")
    for i in range(25):
        log.info("worker %d line %02d", worker_no, i)
    log.debug("debug lines must not appear in the file")
    return worker_no


if __name__ == "__main__":
    LOG_PATH.parent.mkdir(exist_ok=True)
    ctx = mp.get_context("spawn")
    q = ctx.Queue(-1)
    listener = start_listener(q, LOG_PATH)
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
    assert all(line.startswith("SpawnPoolWorker-") for line in lines)
    for w in range(4):
        assert sum(f"worker {w} line" in line for line in lines) == 25
    print("All checks passed! On to lesson 15.")
