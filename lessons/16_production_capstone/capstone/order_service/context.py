"""Request-scoped context (lesson 10)."""
import contextlib
import uuid
from contextvars import ContextVar

request_id: ContextVar[str] = ContextVar("request_id", default="-")
order_id: ContextVar[str] = ContextVar("order_id", default="-")


@contextlib.contextmanager
def order_context(oid):
    """Everything logged inside this block, in any module, carries these IDs."""
    t1 = request_id.set(uuid.uuid4().hex[:12])
    t2 = order_id.set(str(oid))
    try:
        yield
    finally:
        order_id.reset(t2)
        request_id.reset(t1)
