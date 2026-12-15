"""Application core: the order placement use-case implemented as a class."""

from core_entity import Order, OrderStatus
from ports_repository import OrderRepositoryPort, PaymentGatewayPort, NotificationPort


class OrderPlacementService:
    """Business logic for placing an order.

    It coordinates the persistence, payment and notification ports
    without knowing anything about their concrete implementations.
    """

    def __init__(
        self,
        repository: OrderRepositoryPort,
        payment_gateway: PaymentGatewayPort,
        notifier: NotificationPort,
    ) -> None:
        self._repository = repository
        self._payment_gateway = payment_gateway
        self._notifier = notifier

    def place_order(self, order: Order) -> Order:
        """Validate, charge and persist the order, then notify the customer.

        Returns the persisted order (with its final status updated).
        """
        if order.is_empty():
            raise ValueError("Cannot place an empty order.")

        if order.status is not OrderStatus.PLACED:
            raise ValueError("Order has already been processed.")

        if self._repository.find_by_id(order.order_id) is not None:
            raise ValueError(f"Order {order.order_id} already exists.")

        charged = self._payment_gateway.charge(order.customer_id, order.total_cents())

        if charged:
            order.mark_paid()
            self._repository.save(order)
            self._notifier.notify(
                order.customer_id,
                f"Order {order.order_id} confirmed for {order.total_cents()} cents.",
            )
        else:
            order.mark_rejected()
            self._repository.save(order)
            self._notifier.notify(
                order.customer_id,
                f"Payment failed for order {order.order_id}.",
            )

        return order

    def get_order(self, order_id: str) -> Order:
        """Return a stored order, raising if it cannot be found."""
        order = self._repository.find_by_id(order_id)
        if order is None:
            raise KeyError(f"Order {order_id} not found.")
        return order

    def list_orders(self) -> list:
        """Return every stored order."""
        return self._repository.list_all()