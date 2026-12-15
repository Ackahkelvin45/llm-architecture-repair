"""Adapter implementing the notification port by printing to the console."""

from ports_notification import NotificationService


class ConsoleNotificationService(NotificationService):
    """
    Adapter that prints order placement notifications to the console.
    """

    def notify_order_placed(self, order_id: str, customer_id: str) -> None:
        print(f"Notification: order {order_id} placed for customer {customer_id}")