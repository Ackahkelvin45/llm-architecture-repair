"""Application/business logic for placing orders, expressed purely in terms of ports."""
from typing import List, Tuple
from core_domain import Order, OrderLine, Customer, Money
from core_exceptions import PaymentFailedError, OrderNotFoundError
from ports_order_repository import OrderRepository
from ports_payment_gateway import PaymentGateway
from ports_notification import NotificationSender


class OrderPlacementService:
    """Coordinates the domain logic required to place a customer order.

    This class is the core business-logic Service of the hexagon: it depends
    only on ports (abstract interfaces), never on concrete adapters.
    """

    def __init__(self, repository: OrderRepository, payment_gateway: PaymentGateway,
                 notification_sender: NotificationSender):
        self._repository = repository
        self._payment_gateway = payment_gateway
        self._notification_sender = notification_sender

    def place_order(self, customer: Customer, items: List[Tuple[str, int, Money]]) -> Order:
        """Create, charge and persist a new order for the given customer.

        `items` is a list of (product_id, quantity, unit_price) tuples.
        """
        order = Order(customer)
        for product_id, quantity, unit_price in items:
            order.add_line(OrderLine(product_id, quantity, unit_price))

        total = order.total()
        payment_result = self._payment_gateway.charge(customer, total)
        if not payment_result.success:
            raise PaymentFailedError(f"Payment declined: {payment_result.reason}")

        order.mark_paid()
        self._repository.save(order)
        self._notification_sender.send(
            recipient=customer.email,
            subject="Order confirmation",
            message=f"Your order {order.order_id} for {total} has been placed.",
        )
        return order

    def get_order(self, order_id: str) -> Order:
        """Retrieve a previously placed order or raise OrderNotFoundError."""
        try:
            return self._repository.get(order_id)
        except KeyError as exc:
            raise OrderNotFoundError(f"Order {order_id} not found") from exc

    def list_orders(self) -> List[Order]:
        """Return all orders known to the system."""
        return self._repository.list_all()