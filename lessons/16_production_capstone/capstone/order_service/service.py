"""Business logic. Notice: no logging configuration anywhere in here, only getLogger(__name__)."""
import contextlib
import logging
import time
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass

from .context import order_context

logger = logging.getLogger(__name__)          # "order_service.service"

try:
    from opentelemetry import trace
    _tracer = trace.get_tracer(__name__)
    def _span(name):
        return _tracer.start_as_current_span(name)
except ImportError:                            # pragma: no cover
    def _span(name):
        return contextlib.nullcontext()


class PaymentDeclined(Exception):
    pass


class GatewayTimeout(Exception):
    pass


@dataclass
class Order:
    id: int
    sku: str
    qty: int
    card: str


STOCK = {"PEN": 100, "INK": 5, "PAD": 0}


def reserve_stock(order):
    available = STOCK.get(order.sku)
    if available is None:
        raise ValueError(f"unknown sku {order.sku!r}")
    if available < order.qty:
        logger.warning("insufficient stock for %s: wanted %d, have %d", order.sku, order.qty, available)
        return False
    STOCK[order.sku] = available - order.qty
    logger.debug("reserved %d x %s (left %d)", order.qty, order.sku, STOCK[order.sku])
    return True


def charge(order, attempts=3):
    """Fake gateway: cards ending in 0002 are declined, 0003 time out twice before succeeding."""
    for attempt in range(1, attempts + 1):
        with _span("charge"):
            logger.debug("charging card %s (attempt %d)", order.card, attempt)   # redacted by the filter
            if order.card.endswith("0002"):
                raise PaymentDeclined("card declined")
            if order.card.endswith("0003") and attempt < 3:
                logger.warning("gateway timeout, retrying (attempt %d/%d)", attempt, attempts)
                time.sleep(0.01)
                continue
            return True
    raise GatewayTimeout("gateway did not answer")


def process_order(order):
    """Returns a status string. Every log line inside carries request_id and order_id."""
    with order_context(order.id), _span("process_order"):
        start = time.perf_counter()
        logger.info("processing order", extra={"sku": order.sku, "qty": order.qty})
        try:
            if not reserve_stock(order):
                status = "out_of_stock"
            else:
                charge(order)
                status = "ok"
        except PaymentDeclined:
            logger.warning("payment declined")                     # expected: WARNING, no traceback
            status = "declined"
        except Exception:
            logger.exception("order failed unexpectedly")          # unexpected: ERROR + traceback
            status = "error"
        duration_ms = round((time.perf_counter() - start) * 1000, 1)
        logger.info("order processed", extra={"status": status, "duration_ms": duration_ms})
        return status


def run_batch(orders, workers=3):
    logger.info("batch started", extra={"orders": len(orders), "workers": workers})
    with ThreadPoolExecutor(max_workers=workers, thread_name_prefix="worker") as pool:
        results = list(pool.map(process_order, orders))
    summary = {s: results.count(s) for s in sorted(set(results))}
    logger.info("batch finished", extra={"summary": summary})
    return results
