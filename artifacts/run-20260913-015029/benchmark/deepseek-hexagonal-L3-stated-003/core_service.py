"""Core application service holding order placement business logic."""

from core_order import Order, OrderItem, OrderRepositoryPort, PaymentGatewayPort


class OrderService:
    """Place orders by coordinating the core ports.

    properties: stateful
    """

    def __init__(
        self,
        repository: OrderRepositoryPort,
        gateway: PaymentGatewayPort,
    ) -> None:
        self._repository = repository
        self._gateway = gateway

    def place_order(
        self,
        customer_id: str,
        raw_items: list[tuple[str, int, int]],
    ) -> str:
        """Validate, charge, and persist a new order; return its id."""
        order_id = self._repository.next_id()
        order = Order(order_id, customer_id)
        for sku, quantity, unit_price_cents in raw_items:
            if quantity <= 0 or unit_price_cents <= 0:
                raise ValueError("quantity and price must be positive")
            order.add_item(OrderItem(sku, quantity, unit_price_cents))

        if not order.items:
            raise ValueError("order must contain at least one item")

        charged = self._gateway.charge(order.customer_id, order.total_cents())
        if not charged:
            raise RuntimeError("payment declined")

        order.mark_placed()
        self._repository.save(order)
        return order.order_id