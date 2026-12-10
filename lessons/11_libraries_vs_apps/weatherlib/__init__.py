"""weatherlib: a well-behaved demo library.

It emits logs under the "weatherlib" logger tree and configures nothing
except a NullHandler.
"""
import logging

from .client import get_forecast  # noqa: F401

logging.getLogger(__name__).addHandler(logging.NullHandler())
