"""Driven adapter: an in-memory order store.

properties: stateful
"""

from __future__ import annotations


class InMemoryOrderStore:
    """Driven adapter persisting order records in a dictionary.

    properties: stateful
    """

    def __init__(self) -> None:
        self._rows: dict[str, dict] = {}

    def save(self, order_id: str, customer_id: str, total_cents: int, status: str) -> None:
        self._rows[order_id] = {
            "order_id": order_id,
            "customer_id": customer_id,
            "total_cents": total_cents,
            "status": status,
        }

    def load(self, order_id: str) -> dict | None:
        row = self._rows.get(order_id)
        return dict(row) if row is not None else None