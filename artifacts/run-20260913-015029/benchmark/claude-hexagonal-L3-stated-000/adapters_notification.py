"""Notification adapter module.

Implements the NotificationPort defined in the ports layer to deliver
messages through a simple console output.
"""

from ports_registration import NotificationPort


class ConsoleNotificationAdapter(NotificationPort):
    """Sends notifications by printing them to the console.

    properties: notifier
    """

    def notify(self, email: str, message: str) -> None:
        print(f"[notification to {email}]: {message}")