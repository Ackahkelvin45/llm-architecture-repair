"""Concrete notification gateway implementations."""

from application_interfaces import NotificationGateway


class ConsoleNotificationGateway(NotificationGateway):
    """Sends notifications by printing them to standard output."""

    def notify_order_placed(self, customer_id: str, order_id: str):
        """Print a human-readable notification message."""
        print(f"[notification] Customer {customer_id}: your order {order_id} has been placed.")