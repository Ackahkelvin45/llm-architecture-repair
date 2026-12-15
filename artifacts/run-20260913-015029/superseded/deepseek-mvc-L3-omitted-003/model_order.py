"""Domain model for order placement."""

from dataclasses import dataclass, field
from typing import List


@dataclass
class OrderLine:
    """A single line item within an order."""

    sku: str
    quantity: int
    unit_price: float

    @property
    def subtotal(self) -> float:
        """Return the line subtotal (quantity times unit price)."""
        return self.quantity * self.unit_price


@dataclass
class Order:
    """Aggregate representing a customer order."""

    order_id: str
    customer: str
    lines: List[OrderLine] = field(default_factory=list)
    status: str = "draft"

    def add_line(self, line: OrderLine) -> None:
        """Append a line item to the order."""
        self.lines.append(line)

    @property
    def total(self) -> float:
        """Return the order total across all lines."""
        return sum(line.subtotal for line in self.lines)

    @property
    def item_count(self) -> int:
        """Return the total number of units in the order."""
        return sum(line.quantity for line in self.lines)


# model_repository.py
"""Persistence abstraction for orders (in-memory model store)."""

from typing import Dict, List
from model_order import Order


class OrderRepository:
    """In-memory repository that stores and retrieves order aggregates."""

    def __init__(self) -> None:
        self._orders: Dict[str, Order] = {}

    def save(self, order: Order) -> None:
        """Persist an order under its id."""
        self._orders[order.order_id] = order

    def get(self, order_id: str) -> Order:
        """Retrieve an order by id, raising KeyError if absent."""
        return self._orders[order_id]

    def list_all(self) -> List[Order]:
        """Return all stored orders."""
        return list(self._orders.values())


# model_service.py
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


# controller_order.py
"""Controller translating request payloads into service calls."""

from typing import List
from model_service import OrderService
from model_order import Order


class OrderController:
    """Handles order-related requests and returns view-ready responses."""

    def __init__(self, service: OrderService) -> None:
        self._service = service

    def place_order(self, request: dict) -> dict:
        """Handle order placement, returning a serialisable result."""
        try:
            customer = request.get("customer")
            if not customer:
                raise ValueError("customer is required")
            order = self._service.place_order(customer, request.get("lines", []))
            return {"ok": True, "data": self._serialize(order)}
        except (KeyError, ValueError) as exc:
            return {"ok": False, "error": str(exc)}

    def get_order(self, order_id: str) -> dict:
        """Handle a request for a single order."""
        try:
            order = self._service.get_order(order_id)
            return {"ok": True, "data": self._serialize(order)}
        except KeyError:
            return {"ok": False, "error": f"order {order_id} not found"}

    def quote_order(self, order_id: str) -> dict:
        """Handle a pricing quote request for an order."""
        try:
            return {"ok": True, "data": self._service.quote(order_id)}
        except KeyError:
            return {"ok": False, "error": f"order {order_id} not found"}

    @staticmethod
    def _serialize(order: Order) -> dict:
        """Convert an order aggregate into a plain dictionary."""
        return {
            "order_id": order.order_id,
            "customer": order.customer,
            "status": order.status,
            "lines": [
                {
                    "sku": line.sku,
                    "quantity": line.quantity,
                    "unit_price": line.unit_price,
                    "subtotal": line.subtotal,
                }
                for line in order.lines
            ],
            "item_count": order.item_count,
            "total": round(order.total, 2),
        }


# view_order.py
"""View layer rendering controller responses as text output."""

from typing import List


class OrderView:
    """Renders controller result dictionaries into human-readable text."""

    def render(self, result: dict) -> str:
        """Render a single controller result as a formatted string."""
        if not result.get("ok"):
            return f"[ERROR] {result.get('error', 'unknown error')}"
        return self._render_data(result["data"])

    def render_summary(self, result: dict) -> str:
        """Render a short one-line summary of an order quote."""
        if not result.get("ok"):
            return f"[ERROR] {result.get('error', 'unknown error')}"
        data = result["data"]
        return (
            f"Order {data['order_id']} for {data['customer']}: "
            f"subtotal={data['subtotal']} tax={data['tax']} "
            f"shipping={data['shipping']} total={data['grand_total']}"
        )

    def _render_data(self, data: dict) -> str:
        """Format an order dictionary into a multi-line block."""
        lines: List[str] = [
            f"Order {data['order_id']} ({data['status']}) for {data['customer']}",
        ]
        for line in data["lines"]:
            lines.append(
                f"  - {line['sku']} x{line['quantity']} "
                f"@ {line['unit_price']} = {line['subtotal']}"
            )
        lines.append(f"  items: {data['item_count']}, total: {data['total']}")
        return "\n".join(lines)


# controller_wiring.py
"""Composition root wiring model, controller, and view together."""

from model_repository import OrderRepository
from model_service import OrderService
from controller_order import OrderController
from view_order import OrderView


def build_order_system() -> tuple:
    """Build and return a wired (controller, view) pair."""
    repository = OrderRepository()
    service = OrderService(repository)
    controller = OrderController(service)
    view = OrderView()
    return controller, view


def main() -> None:
    """Run a small end-to-end demonstration of the order flow."""
    controller, view = build_order_system()

    placed = controller.place_order(
        {
            "customer": "Ada Lovelace",
            "lines": [
                {"sku": "WIDGET", "quantity": 2, "unit_price": 25.0},
                {"sku": "GIZMO", "quantity": 3, "unit_price": 40.0},
            ],
        }
    )
    print(view.render(placed))

    order_id = placed["data"]["order_id"]
    print()
    print(view.render_summary(controller.quote_order(order_id)))

    print()
    print(view.render(controller.get_order("ORD-9999")))


if __name__ == "__main__":
    main()