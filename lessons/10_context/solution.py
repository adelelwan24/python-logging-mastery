"""Lesson 10 solution."""
import contextlib
import io
import logging
from contextvars import ContextVar

job_id_var: ContextVar[str] = ContextVar("job_id", default="-")
user_var: ContextVar[str] = ContextVar("user", default="-")


@contextlib.contextmanager
def job_context(job_id, user):
    t1 = job_id_var.set(job_id)
    t2 = user_var.set(user)
    try:
        yield
    finally:
        user_var.reset(t2)
        job_id_var.reset(t1)


class ContextFilter(logging.Filter):
    def filter(self, record):
        record.job_id = job_id_var.get()
        record.user = user_var.get()
        return True


class UserAdapter(logging.LoggerAdapter):
    def process(self, msg, kwargs):
        return f"{msg} (by {self.extra['user']})", kwargs


if __name__ == "__main__":
    import asyncio

    stream = io.StringIO()
    h = logging.StreamHandler(stream)
    h.addFilter(ContextFilter())
    h.setFormatter(logging.Formatter("%(job_id)s %(user)s %(message)s"))
    logging.basicConfig(level=logging.INFO, handlers=[h])

    async def run_job(job_id, user):
        with job_context(job_id, user):
            logging.getLogger("jobs").info("start")
            await asyncio.sleep(0)
            UserAdapter(logging.getLogger("jobs.audit"), {"user": user}).info("deleted row")
            logging.getLogger("jobs").info("end")

    async def main():
        await asyncio.gather(run_job("J1", "ada"), run_job("J2", "bob"))

    asyncio.run(main())
    logging.getLogger("jobs").info("idle")

    got = sorted(stream.getvalue().splitlines())
    expected = sorted([
        "J1 ada start", "J1 ada deleted row (by ada)", "J1 ada end",
        "J2 bob start", "J2 bob deleted row (by bob)", "J2 bob end",
        "- - idle",
    ])
    assert got == expected, f"\nexpected: {expected}\ngot:      {got}"
    print("All checks passed! On to lesson 11.")
