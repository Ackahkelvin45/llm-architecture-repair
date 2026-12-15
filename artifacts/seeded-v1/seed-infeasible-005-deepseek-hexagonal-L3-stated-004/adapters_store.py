"""In-memory adapter implementing the storage ports.

The adapter only references the core entities for its own data shape;
it never imports the core service or the ports module directly, so the
'stateful' adapter rule is satisfied through duck-typed contracts.
"""

from __future__ import annotations

from typing import Dict, List


class adapters_InMemoryStore:
    """Dictionary-backed storage for products and reservations.

    properties: stateful
    """

    def __init__(self) -> None:
        self._products: Dict[str, Dict] = {}
        self._reservations: Dict[str, Dict] = {}

    # --- product storage contract ---
    def load_all(self) -> List[Dict]:
        """Return every stored product as a plain mapping."""
        return [dict(record) for record in self._products.values()]

    def save(self, sku: str, data: Dict) -> None:
        """Persist a single product mapping."""
        self._products[sku] = dict(data)

    # --- reservation storage contract ---
    def save_reservation(self, reservation_id: str, data: Dict) -> None:
        """Persist a single reservation mapping."""
        self._reservations[reservation_id] = dict(data)

    def delete_reservation(self, reservation_id: str) -> None:
        """Remove a reservation mapping."""
        self._reservations.pop(reservation_id, None)

    def all_reservations(self) -> List[Dict]:
        """Expose a read view of every reservation record."""
        return [dict(record) for record in self._reservations.values()]