"""Inbound adapter exposing the reservation feature as a callable API.

Constructs the core service from core entities/behaviour and wires the
storage and notification adapters into it.
"""

from __future__ import annotations

from typing import Dict, List

from core_entities import core_Product
from core_services import core_InventoryService
from adapters_mapper import adapters_ProductMapper
from adapters_notifier import adapters_OutboxNotifier
from adapters_store import adapters_InMemoryStore


class adapters_InventoryApi:
    """Inbound adapter translating dict payloads into core operations.

    properties: stateful
    """

    def __init__(self, seed_products: List[Dict] | None = None) -> None:
        self._store = adapters_InMemoryStore()
        self._mapper = adapters_ProductMapper()
        self._notifier = adapters_OutboxNotifier()
        self._seed(seed_products or [])

        products: Dict[str, core_Product] = {
            record["sku"]: self._mapper.to_core(record)
            for record in self._store.load_all()
        }
        self._service = core_InventoryService(products)

    def _seed(self, seed_products: List[Dict]) -> None:
        for record in seed_products:
            self._store.save(record["sku"], record)

    def _persist_products(self) -> None:
        for product in self._service.list_products():
            self._store.save(product.sku, self._mapper.from_core(product))

    def list_products(self) -> List[Dict]:
        """Return all products as plain dictionaries."""
        return [self._mapper.from_core(p) for p in self._service.list_products()]

    def reserve(self, sku: str, quantity: int, customer: str) -> Dict:
        """Reserve inventory and return a serializable result."""
        reservation = self._service.reserve(sku, quantity, customer)
        self._persist_products()
        self._store.save_reservation(
            reservation.reservation_id,
            {
                "reservation_id": reservation.reservation_id,
                "sku": reservation.sku,
                "quantity": reservation.quantity,
                "customer": reservation.customer,
                "created_at": reservation.created_at.isoformat(),
            },
        )
        self._notifier.notify(
            customer, f"reserved {quantity} x {sku} ({reservation.reservation_id})"
        )
        return {
            "reservation_id": reservation.reservation_id,
            "sku": reservation.sku,
            "quantity": reservation.quantity,
            "customer": reservation.customer,
        }

    def release(self, reservation_id: str) -> Dict:
        """Cancel a reservation and return stock to the product."""
        reservation = self._service.release(reservation_id)
        self._persist_products()
        self._store.delete_reservation(reservation_id)
        self._notifier.notify(
            reservation.customer, f"released reservation {reservation_id}"
        )
        return {"reservation_id": reservation_id, "released": True}

    def outbox(self) -> List[str]:
        """Expose notifications emitted so far."""
        return self._notifier.inbox()