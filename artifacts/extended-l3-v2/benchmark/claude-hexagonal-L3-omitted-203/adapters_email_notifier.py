from ports_notification import NotificationPort


class EmailNotifierAdapter(NotificationPort):
    """Driven adapter that simulates sending an order confirmation email."""

    def __init__(self):
        self.sent_messages = []

    def send_confirmation(self, customer_id, order):
        message = (
            f"Dear {customer_id}, your order {order.order_id} totalling "
            f"{order.total_amount()} is confirmed."
        )
        self.sent_messages.append(message)
        print(f"[EmailNotifier] {message}")