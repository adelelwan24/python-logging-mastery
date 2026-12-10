"""Lesson 09 solution."""
import logging
import logging.config

CONFIG = {
    "version": 1,
    "disable_existing_loggers": False,
    "formatters": {
        "plain": {"format": "%(levelname)s|%(name)s|%(message)s"},
        "metric": {"format": "METRIC %(message)s"},
    },
    "handlers": {
        # ext://sys.stdout is resolved when dictConfig runs, which is inside
        # redirect_stdout in the self-check below.
        "console": {"class": "logging.StreamHandler", "stream": "ext://sys.stdout",
                    "formatter": "plain"},
        "metrics": {"class": "logging.StreamHandler", "stream": "ext://sys.stdout",
                    "formatter": "metric"},
    },
    "loggers": {
        "api": {"level": "DEBUG"},
        "api.metrics": {"level": "INFO", "handlers": ["metrics"], "propagate": False},
    },
    "root": {"level": "WARNING", "handlers": ["console"]},
}


if __name__ == "__main__":
    import contextlib
    import io

    existing = logging.getLogger("worker")

    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        logging.config.dictConfig(CONFIG)
        logging.getLogger("api").debug("a")
        logging.getLogger("api.users").info("b")
        logging.getLogger("api.metrics").debug("hidden")
        logging.getLogger("api.metrics").info("latency=12ms")
        logging.getLogger("other").info("hidden")
        existing.warning("still alive")

    expected = ["DEBUG|api|a", "INFO|api.users|b", "METRIC latency=12ms", "WARNING|worker|still alive"]
    got = out.getvalue().splitlines()
    assert got == expected, f"\nexpected: {expected}\ngot:      {got}"
    print("All checks passed! On to lesson 10.")
