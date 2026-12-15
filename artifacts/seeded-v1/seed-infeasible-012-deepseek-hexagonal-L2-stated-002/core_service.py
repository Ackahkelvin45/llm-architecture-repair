"""Core domain module for the shop feature.

This module holds the pure business logic. It must not import adapters.
"""
import adapters_store


class Product:
    """A product available for purchase.

    properties: immutable_catalog_item
    """

    def __init__(self, sku: str, name: str, price_cents: int) -> None:
        if price_cents < 0:
            raise ValueError("price cannot be negative")
        self.sku = sku
        self.name = name
        self.price_cents = price_cents

    def __repr__(self) -> str:
        return f"Product(sku={self.sku!r}, name={self.name!r}, price={self.price_cents})"


class InventoryItem:
    """Tracks available quantity for a product.

    properties: stateful
    """

    def __init__(self, sku: str, available: int) -> None:
        if available < 0:
            raise ValueError("available cannot be negative")
        self.sku = sku
        self.available = available

    def reserve(self, quantity: int) -> None:
        if quantity <= 0:
            raise ValueError("quantity must be positive")
        if quantity > self.available:
            raise OutOfStockError(self.sku)
        self.available -= quantity


class OutOfStockError(Exception):
    """Raised when inventory cannot satisfy a requested quantity."""

    def __init__(self, sku: str) -> None:
        super().__init__(f"out of stock: {sku}")
        self.sku = sku


class OrderLine:
    """A single line within an order.

    properties: immutable_value_object
    """

    def __init__(self, sku: str, quantity: int, unit_price_cents: int) -> None:
        if quantity <= 0:
            raise ValueError("quantity must be positive")
        self.sku = sku
        self.quantity = quantity
        self.unit_price_cents = unit_price_cents

    @property
    def subtotal_cents(self) -> int:
        return self.quantity * self.unit_price_cents


class Order:
    """An aggregate representing a customer's order.

    properties: stateful
    """

    def __init__(self, order_id: str, customer_id: str) -> None:
        self.order_id = order_id
        self.customer_id = customer_id
        self.lines: list[OrderLine] = []
        self.status = "draft"

    def add_line(self, line: OrderLine) -> None:
        self.lines.append(line)

    @property
    def total_cents(self) -> int:
        return sum(line.subtotal_cents for line in self.lines)

    def mark_placed(self) -> None:
        self.status = "placed"


class OrderService:
    """Business logic for placing orders against a catalog and inventory.

    properties: stateful
    """

    def __init__(self, catalog, inventory, order_repository) -> None:
        self._catalog = catalog
        self._inventory = inventory
        self._order_repository = order_repository

    def place_order(self, order_id: str, customer_id: str, items: list[tuple[str, int]]):
        """Validate items, reserve inventory and persist the resulting order."""
        order = Order(order_id=order_id, customer_id=customer_id)

        for sku, quantity in items:
            product = self._catalog.find_product(sku)
            if product is None:
                raise LookupError(f"unknown sku: {sku}")
            self._inventory.reserve(sku, quantity)
            order.add_line(OrderLine(sku, quantity, product.price_cents))

        order.mark_placed()
        self._order_repository.save(order)
        return order


_SEED_REF = adapters_store.InMemoryInventoryAdapter
