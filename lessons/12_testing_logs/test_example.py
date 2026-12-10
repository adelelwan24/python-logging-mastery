"""Lesson 12 example tests. Run:  pytest lessons/12_testing_logs -v"""
import logging
import unittest

import pytest

from shop import GatewayError, RedactFilter, charge


def ok_gateway(amount):
    return None


def make_flaky(failures):
    calls = {"n": 0}

    def gateway(amount):
        calls["n"] += 1
        if calls["n"] <= failures:
            raise GatewayError("timeout")
    return gateway


# ---------------------------------------------------------------- pytest caplog
def test_success_logs_info(caplog):
    caplog.set_level(logging.INFO, logger="shop.payments")
    assert charge(1, 10, ok_gateway)
    assert caplog.record_tuples == [("shop.payments", logging.INFO, "charged order 1")]


def test_retries_then_succeeds(caplog):
    caplog.set_level(logging.INFO, logger="shop.payments")
    charge(2, 10, make_flaky(failures=2))
    levels = [r.levelname for r in caplog.records]
    assert levels == ["WARNING", "WARNING", "INFO"]
    assert all(r.order_id == 2 for r in caplog.records)    # extra= fields are attributes


def test_gives_up_with_error(caplog):
    with caplog.at_level(logging.WARNING, logger="shop.payments"):
        assert not charge(3, 10, make_flaky(failures=99))
    assert caplog.records[-1].levelno == logging.ERROR
    assert "giving up on order 3" in caplog.text


@pytest.mark.parametrize("raw, expected", [
    ("token=abc123", "token=***"),
    ("user=ada password=hunter2", "user=ada password=***"),
    ("nothing secret", "nothing secret"),
])
def test_redact_filter(raw, expected):
    record = logging.LogRecord("t", logging.INFO, __file__, 1, "%s", (raw,), None)
    assert RedactFilter().filter(record)
    assert record.getMessage() == expected


# ---------------------------------------------------------------- unittest style
class ChargeLogTests(unittest.TestCase):
    def test_assert_logs(self):
        with self.assertLogs("shop.payments", level="WARNING") as cm:
            charge(4, 10, make_flaky(failures=1))
        self.assertEqual(cm.output, ["WARNING:shop.payments:retrying order 4 (attempt 1)"])

    def test_assert_no_logs(self):
        with self.assertNoLogs("shop.payments", level="WARNING"):
            charge(5, 10, ok_gateway)
