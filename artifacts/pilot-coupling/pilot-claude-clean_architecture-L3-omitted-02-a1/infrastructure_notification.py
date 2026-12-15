"""Infrastructure adapter for delivering customer notifications."""

from application_interfaces import NotificationService


class ConsoleNotificationService(NotificationService):
    """Sends notifications by printing to stdout.

    A production implementation might send emails or push notifications;
    this adapter fulfils the same NotificationService port for demo purposes.
    """

    def notify_order_placed(self, customer_id: str, order_id: str) -> None:
        print(f"[notification] Customer {customer_id}: your order {order_id} was placed.")

    def notify_order_cancelled(self, customer_id: str, order_id: str) -> None:
        print(f"[notification] Customer {customer_id}: your order {order_id} was cancelled.")