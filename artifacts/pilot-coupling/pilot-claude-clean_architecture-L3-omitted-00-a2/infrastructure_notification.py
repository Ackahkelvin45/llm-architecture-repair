from application_interfaces import NotificationPort


class ConsoleNotificationService(NotificationPort):
    """Infrastructure adapter that 'sends' notifications by printing them to the console."""

    def notify_order_placed(self, customer_email: str, order_id: str, total: float) -> None:
        print(
            f"[notification] To {customer_email}: your order {order_id} "
            f"totaling {total} has been placed."
        )