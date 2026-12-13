"""Quota-limited agent scratchpad filesystem."""

from .core import QuotaExceededError, Scratchpad

__version__ = "0.1.0"
__all__ = ["QuotaExceededError", "Scratchpad"]
