"""Application/business logic core: orchestrates domain objects via ports."""

from core_domain import Order, OrderItem
from core_exceptions import (
    InsufficientStockError,
    OrderNotFoundError,
    ProductNotFoundError,
    PaymentFailedError,
)


class OrderService:
    """Business logic for placing, paying and cancelling orders.

    This class depends only on abstract ports (interfaces), never on
    concrete adapters, following the Hexagonal Architecture / Ports &
    Adapters pattern. Concrete implementations are injected at runtime
    by the composition root.
    """

    def __init__(self, order_repository, product_repository,
                 payment_gateway, notification_service):
        self._order_repository = order_repository
        self._product_repository = product_repository
        self._payment_gateway = payment_gateway
        self._notification_service = notification_service

    def place_order(self, customer_id: str, requested_items):
        """Create an order, validate stock, charge payment, and persist it.

        requested_items: iterable of (product_id, quantity) tuples.
        """
        order_items = []
        for product_id, quantity in requested_items:
            product = self._product_repository.get_by_id(product_id)
            if product is None:
                raise ProductNotFoundError(f"Product {product_id} not found")
            if not product.has_enough_stock(quantity):
                raise InsufficientStockError(
                    f"Not enough stock for product {product_id}"
                )
            order_items.append(
                OrderItem(product_id, quantity, product.price)
            )

        order = Order(customer_id, order_items)
        total = order.calculate_total()

        payment_ok = self._payment_gateway.charge(customer_id, total)
        if not payment_ok:
            raise PaymentFailedError(
                f"Payment failed for customer {customer_id}"
            )
        order.mark_paid()

        for product_id, quantity in requested_items:
            product = self._product_repository.get_by_id(product_id)
            product.reduce_stock(quantity)

        self._order_repository.save(order)
        self._notification_service.notify(
            customer_id,
            f"Order {order.order_id} placed successfully, total {total:.2f}",
        )
        return order

    def get_order(self, order_id: str):
        """Fetch an order by id, raising if not found."""
        order = self._order_repository.get_by_id(order_id)
        if order is None:
            raise OrderNotFoundError(f"Order {order_id} not found")
        return order

    def cancel_order(self, order_id: str):
        """Cancel a pending order and notify the customer."""
        order = self.get_order(order_id)
        order.cancel()
        self._order_repository.update(order)
        self._notification_service.notify(
            order.customer_id, f"Order {order.order_id} was cancelled"
        )
        return order