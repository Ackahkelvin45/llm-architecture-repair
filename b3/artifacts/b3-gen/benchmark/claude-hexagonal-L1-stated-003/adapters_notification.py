"""Adapter module: concrete secondary adapter implementing the notification port."""

from ports_repository import NotificationPort


class ConsoleNotificationAdapter(NotificationPort):
    """Notification adapter that prints messages to standard output.

    A real system might replace this with an email or SMS adapter while
    keeping the NotificationPort contract unchanged.
    """

    def notify(self, username: str, email: str) -> None:
        """Print a confirmation message simulating an outbound notification."""
        print(f"[notification] Welcome aboard, {username}! A confirmation was sent to {email}.")