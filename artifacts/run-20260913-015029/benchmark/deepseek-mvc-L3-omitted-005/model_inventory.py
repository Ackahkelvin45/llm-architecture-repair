"""In-memory inventory model used to validate stock availability."""

from typing import Dict


class Inventory:
    """Tracks available stock quantities per product id."""

    def __init__(self) -> None:
        self._stock: Dict[str, int] = {}

    def set_stock(self, product_id: str, quantity: int) -> None:
        """Set the available stock quantity for a product."""
        self._stock[product_id] = quantity

    def available(self, product_id: str) -> int:
        """Return the currently available quantity for a product."""
        return self._stock.get(product_id, 0)

    def reserve(self, product_id: str, quantity: int) -> None:
        """Reduce stock by quantity, raising ValueError if insufficient."""
        if quantity <= 0:
            raise ValueError("reserve quantity must be positive")
        if self._stock.get(product_id, 0) < quantity:
            raise ValueError(f"insufficient stock for {product_id}")
        self._stock[product_id] -= quantity