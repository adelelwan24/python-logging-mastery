"""Lesson 02 exercise: configure logging for a small script.

Complete `configure_logging()` so that:
  1. it logs to the file given by `log_path` (overwrite on each run, utf-8)
  2. the threshold is INFO
  3. each line looks like:  LEVEL | message      e.g.  "INFO | job started"
     (hint: %(levelname)s and %(message)s)
  4. it works even if logging was already configured earlier (hint: one argument)

Run:  python lessons/02_basicconfig/exercise.py
"""
import logging
from pathlib import Path

LOG_PATH = Path(__file__).parent / "logs" / "exercise.log"


def configure_logging(log_path):
    log_path.parent.mkdir(exist_ok=True)
    # TODO: call logging.basicConfig(...) here
    pass


def run_job():
    logging.debug("step-by-step details")
    logging.info("job started")
    logging.warning("disk almost full")
    logging.info("job finished")


# ---------------------------------------------------------------- self-check
if __name__ == "__main__":
    logging.warning("this auto-configures the root logger first (the trap!)")
    configure_logging(LOG_PATH)
    run_job()
    logging.shutdown()

    lines = LOG_PATH.read_text(encoding="utf-8").splitlines() if LOG_PATH.exists() else []
    expected = ["INFO | job started", "WARNING | disk almost full", "INFO | job finished"]
    assert lines == expected, f"\nexpected: {expected}\ngot:      {lines}"
    print("All checks passed! On to lesson 03.")
