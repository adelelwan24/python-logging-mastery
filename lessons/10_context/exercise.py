"""Lesson 10 exercise: correlation IDs for a tiny job runner.

1. Implement the `job_context(job_id, user)` context manager: while it is active, every
   log record (from ANY logger) must carry `record.job_id` and `record.user`.
   Outside it, both must be "-". Use ContextVars, and reset them on exit.

2. Implement `ContextFilter.filter` to copy the two ContextVars onto the record.

3. Implement `UserAdapter.process` so that log calls made through it get
   " (by <user>)" appended to the message.

Run:  python lessons/10_context/exercise.py
"""
import contextlib
import io
import logging
from contextvars import ContextVar

job_id_var: ContextVar[str] = ContextVar("job_id", default="-")
user_var: ContextVar[str] = ContextVar("user", default="-")


@contextlib.contextmanager
def job_context(job_id, user):
    # TODO: set both vars, yield, and reset them in a finally block
    yield


class ContextFilter(logging.Filter):
    def filter(self, record):
        return True  # TODO


class UserAdapter(logging.LoggerAdapter):
    def process(self, msg, kwargs):
        return msg, kwargs  # TODO: use self.extra["user"]


# ---------------------------------------------------------------- self-check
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
