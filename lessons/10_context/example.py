"""Lesson 10 example: extra, LoggerAdapter, contextvars request IDs (threads + asyncio),
and a record factory.

Run:  python lessons/10_context/example.py
"""
import asyncio
import logging
import sys
import threading
import uuid
from contextvars import ContextVar

request_id: ContextVar[str] = ContextVar("request_id", default="-")


class RequestIdFilter(logging.Filter):
    def filter(self, record):
        record.request_id = request_id.get()
        return True


handler = logging.StreamHandler(sys.stdout)
handler.addFilter(RequestIdFilter())
handler.setFormatter(logging.Formatter(
    "%(threadName)-10s req=%(request_id)-8s %(name)s: %(message)s",
))
logging.basicConfig(level=logging.INFO, handlers=[handler])
log = logging.getLogger("shop")


def part1_extra():
    print("--- 1. extra= ---")
    fmt = logging.Formatter("%(message)s | order=%(order_id)s", defaults={"order_id": "?"})
    handler.setFormatter(fmt)
    log.info("payment failed", extra={"order_id": 42})
    log.info("no order here")
    try:
        log.info("boom", extra={"message": "reserved!"})
    except KeyError as e:
        print("KeyError:", e)


class OrderAdapter(logging.LoggerAdapter):
    """Puts the context into the message itself, so any format shows it."""

    def process(self, msg, kwargs):
        return f"[order {self.extra['order_id']}] {msg}", kwargs


def part2_adapter():
    print("\n--- 2. LoggerAdapter ---")
    handler.setFormatter(logging.Formatter("%(name)s: %(message)s"))
    order_log = OrderAdapter(log, {"order_id": 7})
    order_log.info("reserved stock")
    order_log.warning("card declined, retrying")


# ---- 3. contextvars: the same code serves many requests concurrently ----
def business_logic(item):
    logging.getLogger("shop.inventory").info("checking stock for %s", item)  # knows nothing about requests


def handle_request(item):
    token = request_id.set(uuid.uuid4().hex[:8])
    try:
        log.info("request started")
        business_logic(item)
        log.info("request finished")
    finally:
        request_id.reset(token)


def part3_threads():
    print("\n--- 3a. contextvars with threads: each thread keeps its own request id ---")
    handler.setFormatter(logging.Formatter("%(threadName)-10s req=%(request_id)-8s %(name)s: %(message)s"))
    threads = [threading.Thread(target=handle_request, args=(item,), name=f"worker-{i}")
               for i, item in enumerate(["apple", "pear", "fig"])]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    log.info("outside any request -> default '-'")


async def handle_async(item):
    request_id.set(uuid.uuid4().hex[:8])   # each Task gets its own copy of the context
    log.info("async start %s", item)
    await asyncio.sleep(0.01)              # other tasks run here
    business_logic(item)
    log.info("async end %s", item)


async def part3_asyncio():
    print("\n--- 3b. contextvars with asyncio: interleaved tasks, IDs never mix ---")
    handler.setFormatter(logging.Formatter("%(taskName)-8s req=%(request_id)-8s %(message)s"))
    await asyncio.gather(*(asyncio.create_task(handle_async(x), name=f"task-{x}")
                           for x in ["kiwi", "lime"]))


def part4_record_factory():
    print("\n--- 4. setLogRecordFactory: context on EVERY record, no filter needed ---")
    old_factory = logging.getLogRecordFactory()

    def factory(*args, **kwargs):
        record = old_factory(*args, **kwargs)
        record.app_version = "1.4.2"
        return record

    logging.setLogRecordFactory(factory)
    handler.setFormatter(logging.Formatter("v%(app_version)s %(name)s: %(message)s"))
    logging.getLogger("third.party.lib").info("even library records carry app_version")
    logging.setLogRecordFactory(old_factory)


if __name__ == "__main__":
    part1_extra()
    part2_adapter()
    part3_threads()
    asyncio.run(part3_asyncio())
    part4_record_factory()
