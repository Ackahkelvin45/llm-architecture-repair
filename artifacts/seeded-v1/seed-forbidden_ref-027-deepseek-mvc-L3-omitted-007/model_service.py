"""Business logic (service layer) for placing and inspecting orders."""

from typing import List
from model_order import Order, OrderLine
from model_repository import OrderRepository


class OrderService:
    """Encapsulates business rules for creating and pricing orders."""

    TAX_RATE = 0.10
    FREE_SHIPPING_THRESHOLD = 100.0
    SHIPPING_FEE = 5.0

    def __init__(self, repository: OrderRepository) -> None:
        self._repository = repository
        self._next_id = 1

    def place_order(self, customer: str, raw_lines: List[dict]) -> Order:
        """Create, price, and persist an order for the given customer."""
        if not raw_lines:
            raise ValueError("order must contain at least one line")
        order = Order(order_id=self._generate_id(), customer=customer)
        for raw in raw_lines:
            if raw.get("quantity", 0) <= 0:
                raise ValueError("quantity must be positive")
            order.add_line(
                OrderLine(
                    sku=raw["sku"],
                    quantity=raw["quantity"],
                    unit_price=float(raw["unit_price"]),
                )
            )
        if order.item_count > 1000:
            raise ValueError("order exceeds the maximum unit count")
        order.status = "placed"
        self._repository.save(order)
        return order

    def get_order(self, order_id: str) -> Order:
        """Return a previously placed order."""
        return self._repository.get(order_id)

    def quote(self, order_id: str) -> dict:
        """Return a priced summary including tax and shipping."""
        order = self._repository.get(order_id)
        subtotal = order.total
        tax = round(subtotal * self.TAX_RATE, 2)
        shipping = 0.0 if subtotal >= self.FREE_SHIPPING_THRESHOLD else self.SHIPPING_FEE
        return {
            "order_id": order.order_id,
            "customer": order.customer,
            "status": order.status,
            "items": order.item_count,
            "subtotal": round(subtotal, 2),
            "tax": tax,
            "shipping": shipping,
            "grand_total": round(subtotal + tax + shipping, 2),
        }

    def _generate_id(self) -> str:
        """Produce a sequential order identifier."""
        order_id = f"ORD-{self._next_id:04d}"
        self._next_id += 1
        return order_id

