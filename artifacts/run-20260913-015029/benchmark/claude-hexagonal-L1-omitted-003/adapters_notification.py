"""Notification adapter module.

Provides a concrete implementation of the NotificationPort that prints
notifications to the console, simulating an email/SMS gateway.
"""

from ports_output import NotificationPort


class ConsoleNotificationAdapter(NotificationPort):
    """Driven adapter implementing NotificationPort via console output."""

    def __init__(self):
        self.sent_messages = []

    def notify(self, message: str):
        self.sent_messages.append(message)
        print(f"[NOTIFICATION]: {message}")