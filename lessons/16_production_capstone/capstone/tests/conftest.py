import logging
import sys
from pathlib import Path

import pytest

# Make `import order_service` work when pytest runs from any directory.
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from order_service import service  # noqa: E402
from order_service.logging_setup import stop_logging  # noqa: E402


@pytest.fixture(autouse=True)
def fresh_state():
    """Reset stock and any logging configuration between tests (lesson 12: don't leak config)."""
    saved = dict(service.STOCK)
    yield
    service.STOCK.clear()
    service.STOCK.update(saved)
    stop_logging()
    root = logging.getLogger()
    for h in list(root.handlers):
        root.removeHandler(h)
        h.close()
