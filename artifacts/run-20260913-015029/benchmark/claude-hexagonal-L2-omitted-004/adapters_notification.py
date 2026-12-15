"""Adapter layer: console-based implementation of the NotifierPort.

Represents a concrete "driven" adapter that could be replaced by a real
email/SMS gateway without changing the core service.
"""

from ports_notifier import NotifierPort


class ConsoleNotifierAdapter(NotifierPort):
    """Notifier adapter that prints registration notifications to console.

    Stands in for a real email/SMS provider in this demonstration.
    """

    def notify_registration(self, email: str, username: str) -> None:
        print(f"[Notification] Welcome {username}! A confirmation was sent to {email}.")