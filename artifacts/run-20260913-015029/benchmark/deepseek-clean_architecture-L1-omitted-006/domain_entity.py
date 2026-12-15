"""Domain layer: pure business entities with no external dependencies."""

import uuid
from dataclasses import dataclass, field


@dataclass
class Product:
    """A sellable product with a price and available stock.

    The entity encapsulates stock mutation so that inventory rules live in
    the domain rather than in the application or infrastructure layers.
    """

    sku: str
    name: str
    price: float
    stock: int

    def reduce_stock(self, quantity: int) -> None:
        """Decrease available stock by ``quantity``.

        Args:
            quantity: Number of units to remove from inventory.

        Raises:
            ValueError: If ``quantity`` is negative.
            RuntimeError: If there is not enough stock.
        """
        if quantity < 0:
            raise ValueError("quantity must not be negative")
        if quantity > self.stock:
            raise RuntimeError(f"insufficient stock for {self.sku}")
        self.stock -= quantity


@dataclass
class Order:
    """An order aggregate representing a customer purchase."""

    order_id: str
    customer_id: str
    sku: str
    quantity: int
    total: float

    @classmethod
    def create(
        cls,
        customer_id: str,
        sku: str,
        quantity: int,
        total: float,
    ) -> "Order":
        """Factory that builds an ``Order`` with a freshly generated id.

        Args:
            customer_id: Identifier of the purchasing customer.
            sku: Product identifier being purchased.
            quantity: Number of units purchased.
            total: Total monetary value of the order.

        Returns:
            A new ``Order`` instance with a UUID-based identifier.
        """
        return cls(
            order_id=str(uuid.uuid4()),
            customer_id=customer_id,
            sku=sku,
            quantity=quantity,
            total=total,
        )