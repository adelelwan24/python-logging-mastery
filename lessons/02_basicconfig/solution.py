"""Lesson 02 solution."""
import logging
from pathlib import Path

LOG_PATH = Path(__file__).parent / "logs" / "solution.log"


def configure_logging(log_path):
    log_path.parent.mkdir(exist_ok=True)
    logging.basicConfig(
        filename=log_path,
        filemode="w",
        encoding="utf-8",
        level=logging.INFO,
        format="%(levelname)s | %(message)s",
        force=True,  # replaces the handler that the first logging.warning() created
    )


def run_job():
    logging.debug("step-by-step details")
    logging.info("job started")
    logging.warning("disk almost full")
    logging.info("job finished")


if __name__ == "__main__":
    logging.warning("this auto-configures the root logger first (the trap!)")
    configure_logging(LOG_PATH)
    run_job()
    logging.shutdown()

    lines = LOG_PATH.read_text(encoding="utf-8").splitlines()
    expected = ["INFO | job started", "WARNING | disk almost full", "INFO | job finished"]
    assert lines == expected, f"\nexpected: {expected}\ngot:      {lines}"
    print("All checks passed! On to lesson 03.")
