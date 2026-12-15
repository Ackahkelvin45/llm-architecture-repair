"""Infrastructure implementation of the NotificationService port."""

from typing import List

from application_interfaces import NotificationService
from domain_entity import Order


class ConsoleNotificationService(NotificationService):
    """Sends notifications by printing to standard output and logging them.

    A production implementation might send emails, SMS, or push events
    onto a message queue instead.
    """

    def __init__(self):
        self.sent_messages: List[str] = []

    def notify_order_placed(self, order: Order) -> None:
        message = f"Order {order.order_id} placed for customer {order.customer_id}"
        self.sent_messages.append(message)
        print(message)

    def notify_order_cancelled(self, order: Order) -> None:
        message = f"Order {order.order_id} was cancelled"
        self.sent_messages.append(message)
        print(message)