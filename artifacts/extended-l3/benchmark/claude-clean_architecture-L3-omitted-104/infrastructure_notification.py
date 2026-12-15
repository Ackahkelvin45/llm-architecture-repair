from application_ports import NotificationPort


class ConsoleNotificationService(NotificationPort):
    """Notification adapter that writes order confirmation messages to stdout."""

    def notify_order_placed(self, customer_id, order_id, total_amount):
        print(
            f"[notification] Customer {customer_id}: order {order_id} "
            f"placed, total ${total_amount:.2f}"
        )