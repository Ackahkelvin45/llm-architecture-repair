"""Application layer: orchestrates domain entities via ports.

Core depends only on core_domain and ports, never on adapters, keeping
the business logic independent of concrete infrastructure.
"""

from core_domain import Order, OrderItem, InsufficientStockError, PaymentDeclinedError
from ports_order import OrderRepositoryPort, PaymentGatewayPort, StockCheckerPort


class OrderService:
    """Business logic for placing customer orders.

    Coordinates stock verification, payment charging and persistence,
    all through port abstractions supplied at construction time.
    """

    def __init__(
        self,
        repository: OrderRepositoryPort,
        payment_gateway: PaymentGatewayPort,
        stock_checker: StockCheckerPort,
    ):
        self._repository = repository
        self._payment_gateway = payment_gateway
        self._stock_checker = stock_checker

    def place_order(self, order_id: str, customer_id: str, raw_items: list, card_token: str) -> Order:
        """Validate stock, charge payment, persist and return the Order.

        raw_items: list of dicts like {"product_id", "unit_price", "quantity"}
        """
        items = [
            OrderItem(i["product_id"], i["unit_price"], i["quantity"])
            for i in raw_items
        ]

        for item in items:
            if not self._stock_checker.has_stock(item.product_id, item.quantity):
                raise InsufficientStockError(
                    f"Not enough stock for product {item.product_id}"
                )

        order = Order(order_id, customer_id, items)

        charged = self._payment_gateway.charge(order.total, card_token)
        if not charged:
            order.mark_failed()
            self._repository.save(order)
            raise PaymentDeclinedError(f"Payment declined for order {order_id}")

        order.mark_paid()
        self._repository.save(order)
        return order

    def get_order(self, order_id: str):
        """Return a previously placed order, or None if not found."""
        return self._repository.get(order_id)