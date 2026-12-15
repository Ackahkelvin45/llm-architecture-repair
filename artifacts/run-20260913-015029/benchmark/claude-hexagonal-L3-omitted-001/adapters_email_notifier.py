"""Driven adapter implementing the NotificationPort.

In a real system this would send actual emails; here it simply
prints to the console to keep the example dependency-free.
"""

from ports_notification import NotificationPort


class ConsoleNotifier(NotificationPort):
    """Notification adapter that "sends" messages by printing them
    to standard output, simulating an email/SMS gateway.
    """

    def notify(self, recipient_email: str, message: str) -> None:
        print(f"[ConsoleNotifier] To: {recipient_email} | Message: {message}")