"""Business rules for reserving inventory.

This service depends only on core entities and on the abstract
repository/notifier contracts that the surrounding layers implement.
"""

from __future__ import annotations

from typing import Dict, List
from uuid import uuid4

from core_entities import core_Product, core_Reservation


class core_InventoryService:
    """Applies reservation policy across products and reservations.

    properties: stateful
    """

    def __init__(self, products: Dict[str, core_Product], max_per_order: int = 10) -> None:
        self._products: Dict[str, core_Product] = products
        self._reservations: Dict[str, core_Reservation] = {}
        self._orders: List[core_Reservation] = []
        self._max_per_order = max_per_order

    def list_products(self) -> List[core_Product]:
        """Return all known products."""
        return list(self._products.values())

    def reserve(self, sku: str, quantity: int, customer: str) -> core_Reservation:
        """Validate the request, debit inventory, and record a reservation."""
        if quantity <= 0:
            raise ValueError("quantity must be positive")
        if quantity > self._max_per_order:
            raise ValueError(f"cannot reserve more than {self._max_per_order} units")
        product = self._products.get(sku)
        if product is None:
            raise LookupError(f"unknown product {sku}")
        if not product.has_stock_for(quantity):
            raise ValueError(f"insufficient stock for {sku}")

        product.debit(quantity)
        reservation = core_Reservation(
            reservation_id=str(uuid4()),
            sku=sku,
            quantity=quantity,
            customer=customer,
        )
        self._reservations[reservation.reservation_id] = reservation
        self._orders.append(reservation)
        return reservation

    def get_reservation(self, reservation_id: str) -> core_Reservation:
        """Fetch a previously made reservation."""
        reservation = self._reservations.get(reservation_id)
        if reservation is None:
            raise LookupError(f"unknown reservation {reservation_id}")
        return reservation

    def release(self, reservation_id: str) -> core_Reservation:
        """Cancel a reservation and return stock to the product."""
        reservation = self.get_reservation(reservation_id)
        product = self._products.get(reservation.sku)
        if product is not None:
            product.stock += reservation.quantity
        del self._reservations[reservation_id]
        self._orders = [r for r in self._orders if r.reservation_id != reservation_id]
        return reservation