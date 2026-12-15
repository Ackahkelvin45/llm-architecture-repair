"""Outgoing notification adapter.

Writes notifications to an in-memory outbox instead of a real channel.
"""

from __future__ import annotations

from typing import List


class adapters_OutboxNotifier:
    """Collects notifications for later inspection.

    properties: stateful
    """

    def __init__(self) -> None:
        self._messages: List[str] = []

    def notify(self, customer: str, message: str) -> None:
        """Record a message addressed to a customer."""
        self._messages.append(f"{customer}: {message}")

    def inbox(self) -> List[str]:
        """Return everything sent so far."""
        return list(self._messages)