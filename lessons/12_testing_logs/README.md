# Lesson 12: Testing your logs

Logs are behaviour. "We alert on `payment failed`" means that message is part of your contract.
Test it like any other output.

## pytest: the `caplog` fixture

```python
def test_warns_on_retry(caplog):
    caplog.set_level(logging.WARNING, logger="shop.payments")   # make sure the level lets it through
    charge(order_id=7)
    assert "retrying" in caplog.text                              # all formatted output as one string
    assert caplog.records[0].levelname == "WARNING"               # the raw LogRecords
    assert caplog.record_tuples == [("shop.payments", logging.WARNING, "retrying order 7")]
    assert caplog.records[0].order_id == 7                        # extra= fields are attributes
```

| `caplog` API | Purpose |
|--------------|---------|
| `caplog.records` | list of LogRecord objects |
| `caplog.record_tuples` | list of `(logger_name, levelno, message)` tuples: the easiest thing to assert on |
| `caplog.messages` | list of formatted message strings |
| `caplog.text` | all formatted output |
| `caplog.set_level(level, logger=None)` | change a level for this test only (restored afterwards) |
| `with caplog.at_level(level, logger=...)` | the same, as a context manager |
| `caplog.clear()` | forget what has been captured so far |
| `caplog.get_records("setup" / "call" / "teardown")` | records from one phase of the test |

`caplog` attaches its handler to the **root** logger. A logger with `propagate = False` is
invisible to it. Either test through propagation, or attach `caplog.handler` to that logger yourself.

## unittest: `assertLogs` / `assertNoLogs`

```python
with self.assertLogs("shop.payments", level="WARNING") as cm:
    charge(order_id=7)
self.assertEqual(cm.output, ["WARNING:shop.payments:retrying order 7"])

with self.assertNoLogs("shop.payments", level="ERROR"):    # 3.10+
    charge(order_id=8)
```
`assertLogs` fails if **nothing** is logged. It works with pytest too.

## Testing your own handlers, filters and formatters

These are plain objects. Build a `LogRecord` by hand, or log through an isolated logger:

```python
record = logging.LogRecord("x", logging.INFO, __file__, 1, "token=%s", ("abc",), None)
assert RedactFilter().filter(record)
assert record.getMessage() == "token=***"
```

## What to test (and what not to)

- **Do** test: messages people or alerts depend on, the levels of important events, redaction
  (secrets must *never* appear), context fields (request ID present), your custom handlers and formatters.
- **Don't** test: every debug line, or exact formatting that doesn't matter. Over-specific tests
  make logs painful to improve.

## Pitfalls
- The test passes locally but fails in CI: the logger level is set elsewhere. Always call `caplog.set_level`.
- Tests leak configuration into each other: a test that calls `dictConfig` or adds handlers should undo it.
  `caplog` restores levels, but not handlers you added yourself.
- `propagate = False` hides records from `caplog` (see above).

## What you should now know
- [ ] How to use `caplog` and `assertLogs` to check messages, levels and extra fields
- [ ] How to unit-test filters and formatters with hand-made LogRecords
- [ ] What is worth testing in logs

Run the tests in this lesson:
```bash
pytest lessons/12_testing_logs -v
```

**Next:** [Lesson 13: Structured JSON logging](../13_structured_json/README.md)
