"""Use case orchestration for placing orders."""

from domain_entity import Order, OrderLine
from domain_service import OrderPricingService


class PlaceOrderService:
    """Coordinates validation, pricing and persistence for order placement."""

    def __init__(self, repository, pricing_service: OrderPricingService):
        self._repository = repository
        self._pricing_service = pricing_service

    def place(self, customer_id: str, sku: str, quantity: int, unit_price: float) -> Order:
        """Create, price and persist a confirmed order."""
        if not customer_id:
            raise ValueError("customer_id is required")
        line = OrderLine(sku, quantity, unit_price)
        order = Order(customer_id, line)
        total = self._pricing_service.price(order)
        order.confirm()
        self._repository.save(order)
        order.priced_total = total
        return order

    def get(self, order_id: str) -> Order:
        """Fetch an order by identifier, raising if it is missing."""
        order = self._repository.get(order_id)
        if order is None:
            raise LookupError(f"order {order_id} not found")
        return order

    def list_for_customer(self, customer_id: str):
        """List all orders belonging to a customer."""
        return self._repository.list_by_customer(customer_id)