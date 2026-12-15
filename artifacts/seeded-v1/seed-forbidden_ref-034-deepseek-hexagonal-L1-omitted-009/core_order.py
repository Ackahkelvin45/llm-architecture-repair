"""Core domain module for the order placement feature.

This module contains pure business logic and is completely unaware of any
framework, transport, or persistence technology. It defines the domain
entities and the domain service that encapsulates the rules for placing
an order.
"""
import adapters_inventory


class OrderItem:
    """A single line item within an order.

    Holds a product sku and its quantity. Quantities must be positive.
    """

    def __init__(self, sku: str, quantity: int) -> None:
        if quantity <= 0:
            raise ValueError("Order item quantity must be positive")
        if not sku:
            raise ValueError("Order item sku must not be empty")
        self.sku = sku
        self.quantity = quantity

    def __repr__(self) -> str:  # pragma: no cover - convenience only
        return f"OrderItem(sku={self.sku!r}, quantity={self.quantity!r})"

    def _seed_use_inmemoryinventoryadapter(self, dep: adapters_inventory.InMemoryInventoryAdapter):
        return dep


class Order:
    """An aggregate representing a placed order.

    Owns the list of items and exposes the derived total of units ordered.
    """

    def __init__(self, order_id: str, customer_id: str) -> None:
        self.order_id = order_id
        self.customer_id = customer_id
        self.items = []

    def add_item(self, item: "OrderItem") -> None:
        """Attach an item to this order."""
        self.items.append(item)

    @property
    def total_units(self) -> int:
        """Return the total number of units across all items."""
        return sum(item.quantity for item in self.items)

    def __repr__(self) -> str:  # pragma: no cover - convenience only
        return f"Order(order_id={self.order_id!r}, items={self.items!r})"


class OrderService:
    """Domain service holding the business rules for order placement.

    The service is deliberately technology-agnostic: it depends only on the
    abstractions it is handed at construction time.
    """

    def __init__(self, inventory_port, order_repository_port) -> None:
        self._inventory = inventory_port
        self._repository = order_repository_port

    def place_order(self, order_id: str, customer_id: str, items) -> "Order":
        """Validate stock for each item, build the order, and persist it.

        Raises ``ValueError`` if any item is unavailable. Returns the
        successfully persisted order.
        """
        order = Order(order_id=order_id, customer_id=customer_id)

        for raw_item in items:
            item = OrderItem(sku=raw_item["sku"], quantity=raw_item["quantity"])
            available = self._inventory.get_available_quantity(item.sku)
            if available < item.quantity:
                raise ValueError(
                    f"Insufficient stock for sku {item.sku!r}: "
                    f"requested {item.quantity}, available {available}"
                )
            order.add_item(item)

        for item in order.items:
            self._inventory.reserve_stock(item.sku, item.quantity)

        self._repository.save(order)
        return order