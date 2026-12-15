from application_interfaces import PaymentGatewayPort, NotificationPort


class SimplePaymentGateway(PaymentGatewayPort):
    """Fake payment gateway implementation used for demonstration purposes."""

    def __init__(self):
        self.charged = []

    def charge(self, customer_id, amount):
        self.charged.append((customer_id, amount))
        return True


class ConsoleNotificationService(NotificationPort):
    """Notification implementation that writes confirmation messages to the console."""

    def notify_order_confirmed(self, customer_id, order_id):
        print(f"Notification: customer {customer_id}, order {order_id} confirmed.")