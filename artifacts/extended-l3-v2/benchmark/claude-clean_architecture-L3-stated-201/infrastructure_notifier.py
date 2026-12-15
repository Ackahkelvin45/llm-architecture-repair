from application_ports import NotificationPort


class EmailNotifier(NotificationPort):
    """Concrete adapter that sends email notifications for placed orders."""

    def notify_order_placed(self, customer_id, order_id) -> None:
        print(f"Email sent to {customer_id}: order {order_id} placed successfully")