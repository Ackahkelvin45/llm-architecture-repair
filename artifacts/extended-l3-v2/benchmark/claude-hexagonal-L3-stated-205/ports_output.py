"""Driven (output) port definitions.

These interfaces describe capabilities the application needs from the
outside world (e.g. notifications). This module must not import core or
adapters.
"""

from abc import ABC, abstractmethod
from typing import Any, Dict


class NotificationPort(ABC):
    """Abstract contract for sending notifications about domain events."""

    @abstractmethod
    def notify(self, event: str, payload: Dict[str, Any]) -> None:
        """Send a notification describing an event and its payload."""
        raise NotImplementedError