"""Core domain entities and core-defined interfaces.

This module belongs to the `core` layer. It must not import the adapters
layer. It may be imported by ports and adapters.
"""


class Order:
    """Represents a customer order.

    properties: stateful
    """

    def __init__(self, order_id: str, sku: str, quantity: int) -> None:
        """Create an order in the `pending` state."""
        self.order_id = order_id
        self.sku = sku
        self.quantity = quantity
        self.status = "pending"

    def mark_filled(self) -> None:
        """Transition the order to the `filled` state."""
        self.status = "filled"

    def mark_rejected(self) -> None:
        """Transition the order to the `rejected` state."""
        self.status = "rejected"

    def is_fillable(self, available_stock: int) -> bool:
        """Return whether the requested quantity can be satisfied."""
        return available_stock >= self.quantity


class OrderRepositoryPort:
    """Core-defined interface (port) for order persistence.

    Implementations live in the adapters layer. Only core-defined
    interfaces may be referenced by stateful adapters.
    """

    def save(self, order: Order) -> None:
        """Persist the given order."""
        raise NotImplementedError

    def get(self, order_id: str) -> Order:
        """Load an order by id."""
        raise NotImplementedError


class InventoryPort:
    """Core-defined interface (port) for inventory lookups."""

    def available(self, sku: str) -> int:
        """Return available stock for a sku."""
        raise NotImplementedError

    def reserve(self, sku: str, quantity: int) -> None:
        """Reserve stock for a sku."""
        raise NotImplementedError