"""Lesson 03 exercise: debug one subsystem without drowning in noise.

Your app has three subsystems. The root is configured at WARNING (do not change it).
Complete `configure()` so that:
  1. everything under "app.db" logs at DEBUG and above
  2. everything under "app.http" logs at ERROR and above
  3. "app.cache" keeps the default (inherits WARNING from root)
Use setLevel on the right loggers. Do not add handlers.

Then answer the questions in ANSWERS.

Run:  python lessons/03_named_loggers/exercise.py
"""
import io
import logging

stream = io.StringIO()
logging.basicConfig(level=logging.WARNING, stream=stream, format="%(name)s:%(levelname)s")


def configure():
    pass  # TODO


ANSWERS = {
    # What will logging.getLogger("app.db.pool").getEffectiveLevel() return after configure()?
    "db_pool_effective_level": None,          # TODO: a logging constant
    # If "app" had a handler AND root had a handler, how many times would
    # logging.getLogger("app.cache").warning("x") be printed?
    "times_printed": None,                    # TODO: an int
    # Which logger attribute stops a record from going up to its parent's handlers?
    "stop_attribute": None,                   # TODO: a string
}


# ---------------------------------------------------------------- self-check
if __name__ == "__main__":
    configure()
    for name in ("app.db.pool", "app.http.client", "app.cache"):
        lg = logging.getLogger(name)
        lg.debug("d")
        lg.info("i")
        lg.warning("w")
        lg.error("e")

    got = stream.getvalue().split()
    expected = [
        "app.db.pool:DEBUG", "app.db.pool:INFO", "app.db.pool:WARNING", "app.db.pool:ERROR",
        "app.http.client:ERROR",
        "app.cache:WARNING", "app.cache:ERROR",
    ]
    assert got == expected, f"\nexpected: {expected}\ngot:      {got}"
    assert logging.getLogger().level == logging.WARNING, "don't change the root level"
    assert ANSWERS["db_pool_effective_level"] == logging.DEBUG
    assert ANSWERS["times_printed"] == 2
    assert ANSWERS["stop_attribute"] == "propagate"
    print("All checks passed! On to lesson 04.")
