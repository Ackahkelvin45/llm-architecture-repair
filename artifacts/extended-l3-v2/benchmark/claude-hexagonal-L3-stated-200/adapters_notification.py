"""Driven adapter delivering customer notifications."""

from core_interfaces import NotificationInterface


class ConsoleNotificationAdapter(NotificationInterface):
    """Delivers notifications by printing them to standard output.

    properties: stateless
    """

    def notify(self, customer_id, message):
        print(f"[to:{customer_id}] {message}")