"""Notification adapter implementing the notifications output port."""

from ports_notifications import NotificationPort


class ConsoleNotificationAdapter(NotificationPort):
    """Sends customer notifications by printing them to standard output."""

    def __init__(self):
        self._sent_messages = []

    def notify(self, customer_id, message):
        entry = f"[notify:{customer_id}] {message}"
        self._sent_messages.append(entry)
        print(entry)

    def history(self):
        return list(self._sent_messages)