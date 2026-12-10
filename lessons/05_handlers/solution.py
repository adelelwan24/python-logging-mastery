"""Lesson 05 solution."""
import io
import logging
from pathlib import Path


class ListHandler(logging.Handler):
    def __init__(self):
        super().__init__()
        self.lines = []

    def emit(self, record):
        try:
            self.lines.append(self.format(record))
        except Exception:
            self.handleError(record)


def setup(console_stream, errors_path):
    root = logging.getLogger()
    root.setLevel(logging.INFO)

    console = logging.StreamHandler(console_stream)
    console.setLevel(logging.INFO)
    console.setFormatter(logging.Formatter("%(levelname)s:%(message)s"))

    errors = logging.FileHandler(errors_path, mode="w", encoding="utf-8")
    errors.setLevel(logging.ERROR)
    errors.setFormatter(logging.Formatter("%(name)s|%(message)s"))

    root.addHandler(console)
    root.addHandler(errors)


if __name__ == "__main__":
    errors_path = Path(__file__).parent / "logs" / "errors_solution.log"
    errors_path.parent.mkdir(exist_ok=True)
    console = io.StringIO()
    setup(console, errors_path)

    lh = ListHandler()
    lh.setFormatter(logging.Formatter("<%(levelname)s>"))
    logging.getLogger().addHandler(lh)

    log = logging.getLogger("billing")
    log.debug("d")
    log.info("i")
    log.warning("w")
    log.error("e")
    logging.shutdown()

    assert console.getvalue().splitlines() == ["INFO:i", "WARNING:w", "ERROR:e"], console.getvalue()
    assert errors_path.read_text(encoding="utf-8").splitlines() == ["billing|e"]
    assert lh.lines == ["<INFO>", "<WARNING>", "<ERROR>"], lh.lines
    assert logging.getLogger().level == logging.INFO
    print("All checks passed! On to lesson 06.")
