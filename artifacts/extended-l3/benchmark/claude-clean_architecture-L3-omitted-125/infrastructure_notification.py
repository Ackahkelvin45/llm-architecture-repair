"""Infrastructure implementation of the notification gateway."""
from application_interfaces import NotificationGateway


class ConsoleNotificationGateway(NotificationGateway):
    """Sends notifications by printing to the console.

    This stands in for a real integration such as email, SMS, or a
    push-notification service.
    """

    def notify_order_placed(self, customer_id: str, order_id: str, total: str) -> None:
        print(f"[notify] customer={customer_id}: order {order_id} placed, total {total}")

    def notify_order_cancelled(self, customer_id: str, order_id: str) -> None:
        print(f"[notify] customer={customer_id}: order {order_id} cancelled")