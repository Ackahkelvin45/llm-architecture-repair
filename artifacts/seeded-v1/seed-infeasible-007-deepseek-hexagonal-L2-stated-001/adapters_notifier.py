"""Driven adapter: a logger-style customer notifier.

properties: stateful
"""

from __future__ import annotations


class ConsoleNotifier:
    """Driven adapter that records notification messages in memory.

    properties: stateful
    """

    def __init__(self) -> None:
        self._sent: list[tuple[str, str]] = []

    def notify(self, customer_id: str, message: str) -> None:
        self._sent.append((customer_id, message))

    def sent_messages(self) -> list[tuple[str, str]]:
        return list(self._sent)