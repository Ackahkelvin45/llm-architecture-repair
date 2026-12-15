"""Core domain service holding the order placement business logic.

It depends only on the outbound ports, never on concrete adapters.
"""

from core_entity import Order, LineItem


class OrderService:
    """Coordinates order placement: pricing, payment, and persistence.

    Collaborators are injected as port abstractions, keeping the business
    rules free of infrastructure concerns.
    """

    def __init__(self, order_repository, payment_gateway):
        """Wire the service with an OrderRepository and a PaymentGateway port."""
        self._orders = order_repository
        self._payments = payment_gateway

    def place_order(self, order_id: str, customer_id: str, raw_items) -> Order:
        """Build an order, charge the customer, and persist the result.

        `raw_items` is an iterable of (product_id, quantity, unit_price_cents)
        tuples supplied by the driving adapter.
        """
        order = Order(order_id=order_id, customer_id=customer_id)
        for product_id, quantity, unit_price_cents in raw_items:
            order.add_item(
                LineItem(
                    product_id=product_id,
                    quantity=quantity,
                    unit_price_cents=unit_price_cents,
                )
            )

        charged = self._payments.charge(customer_id, order.total_cents())
        if charged:
            order.mark_paid()
        else:
            order.mark_failed()

        self._orders.save(order)
        return order

    def get_order(self, order_id: str):
        """Look up a previously placed order through the repository port."""
        return self._orders.get(order_id)