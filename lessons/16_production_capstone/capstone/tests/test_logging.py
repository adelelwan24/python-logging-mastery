"""Capstone tests: the logs are part of the service's contract."""
import io
import json
import logging

import pytest

from order_service.logging_setup import (ContextFilter, RedactFilter, setup_logging,
                                         stop_logging)
from order_service.service import Order, process_order, run_batch

CARD_OK = "4111 1111 1111 0001"


@pytest.fixture
def ctx_caplog(caplog):
    """caplog whose handler also runs our filters, so records carry request_id/order_id."""
    caplog.handler.addFilter(ContextFilter())
    caplog.handler.addFilter(RedactFilter())
    caplog.set_level(logging.DEBUG, logger="order_service")
    yield caplog
    caplog.handler.filters.clear()


# ------------------------------------------------------------ business log lines
def test_successful_order_logs_status_and_duration(ctx_caplog):
    assert process_order(Order(1, "PEN", 1, CARD_OK)) == "ok"
    done = [r for r in ctx_caplog.records if r.getMessage() == "order processed"]
    assert len(done) == 1
    assert done[0].status == "ok"
    assert isinstance(done[0].duration_ms, float)


def test_declined_is_warning_without_traceback(ctx_caplog):
    assert process_order(Order(2, "PEN", 1, "4111111111110002")) == "declined"
    (rec,) = [r for r in ctx_caplog.records if r.getMessage() == "payment declined"]
    assert rec.levelno == logging.WARNING
    assert rec.exc_info is None


def test_unexpected_error_is_logged_with_traceback(ctx_caplog):
    assert process_order(Order(3, "NOPE", 1, CARD_OK)) == "error"
    (rec,) = [r for r in ctx_caplog.records if r.levelno == logging.ERROR]
    assert rec.exc_info and rec.exc_info[0] is ValueError


# ------------------------------------------------------------------- context
def test_every_line_of_an_order_shares_one_request_id(ctx_caplog):
    process_order(Order(4, "PEN", 1, "4111111111110003"))      # includes retries
    ids = {r.request_id for r in ctx_caplog.records}
    assert len(ids) == 1 and "-" not in ids
    assert {r.order_id for r in ctx_caplog.records} == {"4"}


def test_concurrent_orders_do_not_mix_context(ctx_caplog):
    orders = [Order(i, "PEN", 1, CARD_OK) for i in range(10, 20)]
    run_batch(orders, workers=5)
    per_order = {}
    for r in ctx_caplog.records:
        if r.order_id != "-":
            per_order.setdefault(r.order_id, set()).add(r.request_id)
    assert len(per_order) == 10
    assert all(len(ids) == 1 for ids in per_order.values())
    assert len({next(iter(ids)) for ids in per_order.values()}) == 10   # all distinct


# ------------------------------------------------------------------ security
def test_card_numbers_never_reach_the_output(ctx_caplog):
    process_order(Order(5, "PEN", 1, "4111-1111-1111-0001"))
    text = "\n".join(ctx_caplog.messages)
    assert "4111" not in text
    assert "****0001" in text


@pytest.mark.parametrize("raw", ["password=hunter2", "token=abc", "api_key=XYZ"])
def test_secret_values_are_masked(raw):
    rec = logging.LogRecord("t", logging.INFO, __file__, 1, "request %s", (raw,), None)
    RedactFilter().filter(rec)
    assert rec.getMessage().endswith("=***")


# --------------------------------------------------------- full pipeline (end-to-end)
def test_json_pipeline_end_to_end():
    out = io.StringIO()
    setup_logging(level="DEBUG", fmt="json", stream=out)
    process_order(Order(6, "NOPE", 1, CARD_OK))
    stop_logging()                                     # drain the queue

    lines = [json.loads(line) for line in out.getvalue().splitlines()]
    assert lines, "nothing was logged"
    assert all(line["service"] == "order-service" for line in lines)
    assert all(line["order_id"] == "6" and line["request_id"] != "-" for line in lines)
    (error,) = [line for line in lines if line["level"] == "ERROR"]
    assert "ValueError: unknown sku" in error["exc"]   # traceback kept as its own field


def test_text_pipeline_escapes_injected_newlines():
    out = io.StringIO()
    setup_logging(level="INFO", fmt="text", stream=out)
    logging.getLogger("order_service.auth").warning("bad user %s", "x\nINFO forged line")
    stop_logging()
    lines = out.getvalue().splitlines()
    assert len(lines) == 1 and "x\\nINFO forged line" in lines[0]


def test_invalid_format_is_rejected():
    with pytest.raises(ValueError):
        setup_logging(fmt="xml")
