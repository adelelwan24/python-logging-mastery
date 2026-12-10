"""A small, dependency-free JSON formatter. Lessons 13 to 16 reuse it."""
import json
import logging
from datetime import datetime, timezone

# Every attribute a plain LogRecord has; anything else on a record came from `extra=`
# (or from a filter or record factory).
RESERVED_ATTRS = frozenset(vars(logging.LogRecord("", 0, "", 0, "", (), None))) | {
    "message", "asctime", "taskName",
}


class JsonFormatter(logging.Formatter):
    """Formats each record as one JSON object per line.

    fields:  {output_key: record_attribute} for the standard fields to include
    static:  key/values added to every line (service, env, version...)
    """

    DEFAULT_FIELDS = {"level": "levelname", "logger": "name", "msg": "message"}

    def __init__(self, fields=None, static=None, **kwargs):
        super().__init__(**kwargs)
        self.fields = fields or self.DEFAULT_FIELDS
        self.static = static or {}

    def formatTime(self, record, datefmt=None):
        dt = datetime.fromtimestamp(record.created, tz=timezone.utc)
        return dt.isoformat(timespec="milliseconds").replace("+00:00", "Z")

    def format(self, record):
        record.message = record.getMessage()
        payload = {"ts": self.formatTime(record)}
        payload.update(self.static)
        for key, attr in self.fields.items():
            payload[key] = getattr(record, attr, None)

        for key, value in vars(record).items():
            if key not in RESERVED_ATTRS and not key.startswith("_"):
                payload[key] = value

        if record.exc_info:
            payload["exc"] = self.formatException(record.exc_info)
        if record.stack_info:
            payload["stack"] = self.formatStack(record.stack_info)
        return json.dumps(payload, default=str, ensure_ascii=False)
