"""Infrastructure adapter implementing the NotificationPort.

Simulates sending a notification (e.g. email/SMS) by printing to the
console, keeping the demo dependency-free.
"""

from application_interfaces import NotificationPort


class ConsoleNotificationService(NotificationPort):
    """Prints a human-readable notification to standard output."""

    def notify_order_placed(self, order):
        print(
            f"[notification] Order {order.order_id} for "
            f"{order.customer.name} is now {order.status}. "
            f"Total: {order.total()}"
        )