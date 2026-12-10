# Lesson 06: Formatters: what logs look like

A `Formatter` turns a LogRecord into a string. Each handler has exactly one formatter.

```python
fmt = logging.Formatter(
    fmt="%(asctime)s %(levelname)-8s %(name)s: %(message)s",
    datefmt="%Y-%m-%dT%H:%M:%S",
    style="%",              # or "{" or "$"
    validate=True,          # check the fmt string when the formatter is created
    defaults={"user": "-"}, # 3.10+: values for custom fields that may be missing
)
```

## The three styles

| style | template |
|-------|----------|
| `%` | `"%(levelname)s %(message)s"` |
| `{` | `"{levelname} {message}"`, with format specs: `"{levelname:<8}"` |
| `$` | `"$levelname $message"` |

The style applies **only to the formatter template**. The message itself (`logger.info("x=%s", x)`)
is always `%` style.

## Useful formatting tricks

- `%(levelname)-8s`: pad to 8 characters, so the columns line up
- `%(asctime)s.%(msecs)03d` with `datefmt="%H:%M:%S"`: milliseconds after a custom date format
- `%(name)s:%(lineno)d`: clickable location in many editors
- `%(relativeCreated)6d`: ms since startup, handy for timing

## UTC timestamps

The formatter calls `self.converter` (by default `time.localtime`). For servers, prefer UTC:

```python
class UTCFormatter(logging.Formatter):
    converter = time.gmtime
```

For full ISO 8601 with a timezone, override `formatTime` (see the example).

## Subclassing for full control

`Formatter.format(record)` does the following:
1. `record.message = record.getMessage()`
2. if the format string uses `asctime`, sets `record.asctime = self.formatTime(record, self.datefmt)`
3. `s = self.formatMessage(record)` fills in the template
4. if `record.exc_info` is set, appends `self.formatException(record.exc_info)` (cached in `record.exc_text`)
5. if `record.stack_info` is set, appends `self.formatStack(...)`

Override the step you need:
- `format()`: wrap or post-process the whole line (colors, prefixes)
- `formatTime()`: custom timestamps
- `formatException()`: shorten or flatten tracebacks (for example onto one line for log aggregators)

> **Careful:** don't permanently change shared record attributes in `format()`, such as
> `record.levelname = colored(...)`. The *same record object* goes to every handler, so the file
> handler would get ANSI color codes too. Copy the record or restore the value afterwards.

## Pitfalls
- A custom field such as `%(user)s` raises an error when a record doesn't have it. Use `defaults=`
  (3.10+) or a filter that always sets it (lesson 07).
- `%(asctime)s` uses a comma before the milliseconds by default (`12:00:00,123`). Set
  `default_msec_format` or use your own `datefmt` if you need something else.

## What you should now know
- [ ] The three template styles and where they apply
- [ ] How to produce UTC or ISO 8601 timestamps
- [ ] Which Formatter method to override for which job, and the shared-record trap

**Next:** [Lesson 07: Filters](../07_filters/README.md)
