"""Lesson 07 example: name filter, level-range filter, context injection, redaction,
and the logger-filter vs handler-filter trap.

Run:  python lessons/07_filters/example.py
"""
import logging
import re
import socket
import sys


class MaxLevelFilter(logging.Filter):
    """Keep records BELOW a level (handler levels can only set a minimum)."""

    def __init__(self, max_level):
        super().__init__()
        self.max_level = max_level

    def filter(self, record):
        return record.levelno < self.max_level


class ContextFilter(logging.Filter):
    """Adds static context so formats can use %(hostname)s and %(env)s."""

    def __init__(self, env):
        super().__init__()
        self.hostname = socket.gethostname()
        self.env = env

    def filter(self, record):
        record.hostname = self.hostname
        record.env = self.env
        return True


class RedactFilter(logging.Filter):
    PATTERN = re.compile(r"(password|token|api_key)=\S+", re.IGNORECASE)

    def filter(self, record):
        message = record.getMessage()                    # apply the args first
        redacted = self.PATTERN.sub(r"\1=***", message)
        if redacted != message:
            record.msg, record.args = redacted, ()       # keep msg and args consistent
        return True


def section(title):
    print(f"\n--- {title} ---")


if __name__ == "__main__":
    root = logging.getLogger()
    root.setLevel(logging.DEBUG)

    out = logging.StreamHandler(sys.stdout)
    out.setFormatter(logging.Formatter("OUT [%(env)s@%(hostname)s] %(levelname)s %(name)s: %(message)s"))
    out.addFilter(MaxLevelFilter(logging.ERROR))       # stdout: everything BELOW ERROR
    out.addFilter(ContextFilter(env="dev"))
    out.addFilter(RedactFilter())

    err = logging.StreamHandler(sys.stdout)            # stdout here so the output order is readable
    err.setLevel(logging.ERROR)
    err.setFormatter(logging.Formatter("ERR %(levelname)s %(name)s: %(message)s"))
    err.addFilter(RedactFilter())

    root.addHandler(out)
    root.addHandler(err)
    log = logging.getLogger("app.auth")

    section("level split: INFO goes to OUT, ERROR goes to ERR")
    log.info("user logged in")
    log.error("login service down")

    section("redaction")
    log.info("login attempt user=ada password=%s", "hunter2")
    log.error("bad request token=abc123 api_key=XYZ")

    section("callable filter on a handler: drop health checks")
    out.addFilter(lambda r: "/health" not in r.getMessage())
    log.info("GET /health 200")        # dropped
    log.info("GET /orders 200")        # kept

    section("name filter: only 'app.db' (and children) pass on this handler")
    db_only = logging.StreamHandler(sys.stdout)
    db_only.setFormatter(logging.Formatter("DB-ONLY %(name)s: %(message)s"))
    db_only.addFilter(logging.Filter("app.db"))
    root.addHandler(db_only)
    logging.getLogger("app.db.pool").warning("pool exhausted")   # DB-ONLY + OUT
    logging.getLogger("app.web").warning("slow page")            # OUT only
    root.removeHandler(db_only)

    section("TRAP: a filter on the root LOGGER does not see propagated records")
    root.addFilter(lambda r: False)           # "drop everything"... or does it?
    logging.getLogger("app.web").warning("still printed: the root logger's filter was skipped")
    logging.warning("dropped: logged directly on root, so its filter applies")
