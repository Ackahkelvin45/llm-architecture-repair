"""Driven adapter that sends notifications to the console.

This adapter implements the NotificationPort from the ports layer. It is
not stateful, so it is permitted to depend on the ports layer directly.
"""

from typing import Any, Dict

from ports_output import NotificationPort


class ConsoleNotifier(NotificationPort):
    """Prints notification events to standard output."""

    def notify(self, event: str, payload: Dict[str, Any]) -> None:
        print(f"[NOTIFICATION] event={event} payload={payload}")