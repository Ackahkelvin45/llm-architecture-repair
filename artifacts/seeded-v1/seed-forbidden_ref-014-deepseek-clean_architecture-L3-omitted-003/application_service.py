"""Application layer: orchestrates domain rules against abstract ports."""
from domain_entity import Order, OrderRequest, OrderResult
from infrastructure_store import InMemoryOrderRepository


class InsufficientStockError(Exception):
    """Raised when the requested quantity exceeds available inventory."""


class OrderService:
    """Business logic for validating and placing customer orders."""

    MAX_QUANTITY_PER_ORDER = 50

    def __init__(self, repository: InMemoryOrderRepository,
                 inventory: "dict[str, int]") -> None:
        self._repository = repository
        self._inventory = inventory

    def place_order(self, request: OrderRequest) -> OrderResult:
        """Validate the request, reserve stock, and persist a new order."""
        if request.quantity <= 0:
            return OrderResult.rejected("quantity must be positive")

        if request.quantity > self.MAX_QUANTITY_PER_ORDER:
            return OrderResult.rejected(
                f"quantity exceeds per-order limit of "
                f"{self.MAX_QUANTITY_PER_ORDER}"
            )

        available = self._inventory.get(request.sku, 0)
        if available < request.quantity:
            return OrderResult.rejected(
                f"insufficient stock for sku {request.sku}: "
                f"requested {request.quantity}, available {available}"
            )

        self._inventory[request.sku] = available - request.quantity

        order = Order(
            order_id=self._repository.next_id(),
            customer_id=request.customer_id,
            sku=request.sku,
            quantity=request.quantity,
            total=request.total(),
        )
        self._repository.add(order)
        return OrderResult.success(order.order_id, order.total)

    def order_count(self) -> int:
        """Return how many orders have been accepted so far."""
        return self._repository.count()