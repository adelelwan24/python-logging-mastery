"""All logging configuration for the app lives here, and is applied once from __main__.

Pipeline:

  any thread ─▶ root logger ─▶ ContextQueueHandler ─▶ queue ─▶ QueueListener thread ─▶ console handler
                               │ filters run HERE, in the                          (text or JSON formatter)
                               │ logging thread, where the
                               │ contextvars are still set:
                               │   ContextFilter, RedactFilter
"""
import atexit
import copy
import json
import logging
import logging.config
import logging.handlers
import os
import re
import sys
import threading
from datetime import datetime, timezone

from . import context

try:                                    # optional: trace correlation (lesson 16)
    from opentelemetry import trace as _otel_trace
except ImportError:                     # pragma: no cover
    _otel_trace = None


# ----------------------------------------------------------------------- filters
class ContextFilter(logging.Filter):
    """Copies request/order IDs and the OpenTelemetry trace ID onto every record."""

    def filter(self, record):
        record.request_id = context.request_id.get()
        record.order_id = context.order_id.get()
        record.trace_id = "-"
        if _otel_trace is not None:
            ctx = _otel_trace.get_current_span().get_span_context()
            if ctx.is_valid:
                record.trace_id = format(ctx.trace_id, "032x")
        return True


class RedactFilter(logging.Filter):
    """Masks card numbers and key=value secrets in the final message (lesson 07)."""

    CARD = re.compile(r"\b(?:\d[ -]?){12}(\d{4})\b")
    SECRET = re.compile(r"(?i)\b(password|token|api_key|secret)=\S+")

    def filter(self, record):
        msg = record.getMessage()
        clean = self.SECRET.sub(r"\1=***", self.CARD.sub(r"****\1", msg))
        if clean != msg:
            record.msg, record.args = clean, ()
        return True


# ------------------------------------------------------------------- formatters
_RESERVED = frozenset(vars(logging.LogRecord("", 0, "", 0, "", (), None))) | {"message", "asctime", "taskName"}


class JsonFormatter(logging.Formatter):
    """One JSON object per line (lesson 13)."""

    def __init__(self, static=None):
        super().__init__()
        self.static = static or {}

    def format(self, record):
        ts = datetime.fromtimestamp(record.created, tz=timezone.utc)
        payload = {
            "ts": ts.isoformat(timespec="milliseconds").replace("+00:00", "Z"),
            "level": record.levelname,
            "logger": record.name,
            "msg": record.getMessage(),
            "thread": record.threadName,
            **self.static,
        }
        payload.update({k: v for k, v in vars(record).items()
                        if k not in _RESERVED and not k.startswith("_")})
        if record.exc_info:
            payload["exc"] = self.formatException(record.exc_info)
        elif record.exc_text:                       # traceback already rendered by the queue handler
            payload["exc"] = record.exc_text
        return json.dumps(payload, default=str, ensure_ascii=False)


class TextFormatter(logging.Formatter):
    """Human-friendly, and safe against log injection (lesson 16)."""

    _ESCAPES = str.maketrans({"\r": "\\r", "\n": "\\n", "\x1b": "\\x1b"})

    def formatMessage(self, record):
        return super().formatMessage(record).translate(self._ESCAPES)


# ---------------------------------------------------------------- queue handler
class ContextQueueHandler(logging.handlers.QueueHandler):
    """Like QueueHandler, but keeps the traceback in exc_text (separate from the message),
    so the JSON formatter can still put it in its own "exc" field."""

    def prepare(self, record):
        record = copy.copy(record)
        record.message = record.getMessage()
        record.msg, record.args = record.message, None
        if record.exc_info:
            record.exc_text = logging.Formatter().formatException(record.exc_info)
            record.exc_info = None
        record.stack_info = None
        return record


# -------------------------------------------------------------------- dictConfig
def build_config(level="INFO", fmt="text", stream="ext://sys.stdout", service="order-service"):
    return {
        "version": 1,
        "disable_existing_loggers": False,
        "filters": {
            "context": {"()": ContextFilter},
            "redact": {"()": RedactFilter},
        },
        "formatters": {
            "text": {"()": TextFormatter,
                     "format": "%(asctime)s %(levelname)-7s [%(request_id)s %(order_id)s] "
                               "%(name)s: %(message)s",
                     "datefmt": "%H:%M:%S"},
            "json": {"()": JsonFormatter, "static": {"service": service}},
        },
        "handlers": {
            "console": {"class": "logging.StreamHandler", "stream": stream, "formatter": fmt},
            "queue": {"class": f"{__name__}.ContextQueueHandler",
                      "handlers": ["console"],
                      "respect_handler_level": True,
                      "filters": ["context", "redact"]},
        },
        "loggers": {
            "order_service": {"level": level},
            "urllib3": {"level": "WARNING"},          # an example of taming a noisy library
        },
        "root": {"level": "WARNING", "handlers": ["queue"]},
    }


def setup_logging(level=None, fmt=None, stream="ext://sys.stdout"):
    """Configure logging once, from arguments or the LOG_LEVEL / LOG_FORMAT environment variables.

    Returns the started QueueListener; call stop_logging() (also registered with atexit).
    """
    level = (level or os.getenv("LOG_LEVEL", "INFO")).upper()
    fmt = (fmt or os.getenv("LOG_FORMAT", "text")).lower()
    if fmt not in ("text", "json"):
        raise ValueError(f"LOG_FORMAT must be 'text' or 'json', not {fmt!r}")

    logging.config.dictConfig(build_config(level=level, fmt=fmt, stream=stream))
    listener = logging.getHandlerByName("queue").listener
    listener.start()
    atexit.register(stop_logging)
    _install_excepthooks()
    return listener


def stop_logging():
    handler = logging.getHandlerByName("queue")
    listener = getattr(handler, "listener", None)
    if listener is not None and listener._thread is not None:
        listener.stop()                      # drains the queue: no lost records


def _install_excepthooks():
    log = logging.getLogger("order_service.crash")

    def sys_hook(exc_type, exc, tb):
        if issubclass(exc_type, KeyboardInterrupt):
            sys.__excepthook__(exc_type, exc, tb)
            return
        log.critical("uncaught exception", exc_info=(exc_type, exc, tb))

    def thread_hook(args):
        if issubclass(args.exc_type, SystemExit):
            return
        log.critical("uncaught exception in thread %s", getattr(args.thread, "name", "?"),
                     exc_info=(args.exc_type, args.exc_value, args.exc_traceback))

    sys.excepthook = sys_hook
    threading.excepthook = thread_hook
