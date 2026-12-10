"""Lesson 09 example: dictConfig, the disable_existing_loggers trap, factories, cfg://, YAML.

Run:  python lessons/09_dictconfig/example.py
"""
import logging
import logging.config
import os
import sys
from pathlib import Path

HERE = Path(__file__).parent
(HERE / "logs").mkdir(exist_ok=True)

# A module-level logger created BEFORE any configuration, just like
# `logger = logging.getLogger(__name__)` in your other modules.
early_logger = logging.getLogger("shop.orders")


class EnvFilter(logging.Filter):
    """Used through the "()" factory key."""

    def __init__(self, env):
        super().__init__()
        self.env = env

    def filter(self, record):
        record.env = self.env
        return True


def part1_the_trap():
    print("--- 1. disable_existing_loggers left at its default (True) ---")
    logging.config.dictConfig({
        "version": 1,
        "handlers": {"out": {"class": "logging.StreamHandler", "stream": "ext://sys.stdout"}},
        "root": {"level": "INFO", "handlers": ["out"]},
    })
    early_logger.info("YOU WILL NOT SEE THIS: shop.orders existed before, so it was disabled")
    print("early_logger.disabled =", early_logger.disabled)


def part2_full_config():
    print("\n--- 2. A realistic config ---")
    config = {
        "version": 1,
        "disable_existing_loggers": False,           # the fix
        "formatters": {
            "brief": {"format": "%(levelname)-7s [%(env)s] %(name)s: %(message)s"},
            "brace": {"format": "{asctime} {levelname} {message}", "style": "{",
                      "datefmt": "%H:%M:%S"},
        },
        "filters": {
            "env": {"()": EnvFilter, "env": os.getenv("APP_ENV", "dev")},
        },
        "handlers": {
            "console": {"class": "logging.StreamHandler", "stream": "ext://sys.stdout",
                        "formatter": "brief", "filters": ["env"], "level": "DEBUG"},
            "errors_file": {"class": "logging.FileHandler", "filename": str(HERE / "logs" / "errors.log"),
                            "mode": "w", "encoding": "utf-8", "formatter": "brace"},
            "buffer": {"class": "logging.handlers.MemoryHandler", "capacity": 20,
                       "flushLevel": "ERROR", "target": "errors_file"},  # a handler NAME, not cfg://
        },
        "loggers": {
            "shop.db": {"level": "DEBUG"},
            "noisy.lib": {"level": "ERROR"},
            "shop.audit": {"handlers": ["buffer"], "propagate": False},
        },
        "root": {"level": "INFO", "handlers": ["console"]},
    }
    logging.config.dictConfig(config)

    early_logger.info("visible again: disable_existing_loggers=False")
    logging.getLogger("shop.db").debug("DEBUG allowed for shop.db only")
    logging.getLogger("shop.web").debug("hidden: root is INFO")
    logging.getLogger("noisy.lib").warning("hidden: noisy.lib is ERROR")
    logging.getLogger("shop.audit").info("buffered...")
    logging.getLogger("shop.audit").error("...flushed to errors.log together with the line above")
    logging.shutdown()
    print("errors.log ->", (HERE / "logs" / "errors.log").read_text(encoding="utf-8").strip())


def part3_yaml():
    print("\n--- 3. Loading logging.yaml ---")
    try:
        import yaml
    except ImportError:
        print("pyyaml not installed (pip install pyyaml); skipping")
        return
    with open(HERE / "logging.yaml", encoding="utf-8") as f:
        config = yaml.safe_load(f)
    # Make the relative filename work no matter where we were started from.
    config["handlers"]["file"]["filename"] = str(HERE / "logs" / "from_yaml.log")
    logging.config.dictConfig(config)
    logging.getLogger("shop.db").debug("yaml: debug from shop.db (file only: console is INFO)")
    logging.getLogger("shop.web").info("yaml: info from shop.web")


def part4_incremental():
    print("\n--- 4. incremental=True: change levels at runtime ---")
    logging.config.dictConfig({"version": 1, "incremental": True,
                               "loggers": {"shop.web": {"level": "DEBUG"}}})
    print("shop.web level:", logging.getLevelName(logging.getLogger("shop.web").level))


if __name__ == "__main__":
    part1_the_trap()
    part2_full_config()
    part3_yaml()
    part4_incremental()
    sys.stdout.flush()
