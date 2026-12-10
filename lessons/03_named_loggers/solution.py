"""Lesson 03 solution."""
import io
import logging

stream = io.StringIO()
logging.basicConfig(level=logging.WARNING, stream=stream, format="%(name)s:%(levelname)s")


def configure():
    logging.getLogger("app.db").setLevel(logging.DEBUG)
    logging.getLogger("app.http").setLevel(logging.ERROR)
    # app.cache: nothing to do; it inherits WARNING from root


ANSWERS = {
    "db_pool_effective_level": logging.DEBUG,   # inherited from "app.db"
    "times_printed": 2,                         # once by "app"'s handler, once by root's
    "stop_attribute": "propagate",
}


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
    assert logging.getLogger().level == logging.WARNING
    assert ANSWERS["db_pool_effective_level"] == logging.DEBUG
    assert ANSWERS["times_printed"] == 2
    assert ANSWERS["stop_attribute"] == "propagate"
    print("All checks passed! On to lesson 04.")
