from application_ports import NotificationPort
from domain_entity import Order


class ConsoleNotificationService(NotificationPort):
    """Notification adapter that prints order confirmations to the console."""

    def notify_order_confirmed(self, order: Order) -> None:
        print(
            f"[Notification] Order {order.order_id} confirmed for customer "
            f"{order.customer.name} ({order.customer.email}). Status: {order.status.value}"
        )