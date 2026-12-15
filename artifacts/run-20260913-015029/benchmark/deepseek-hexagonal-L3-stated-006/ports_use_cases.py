from __future__ import annotations

from typing import Protocol

from core_entity import Order


class PlaceOrderUseCase(Protocol):
    """Inbound port describing the place-order use case.

    properties: stateless
    """

    def execute(self, customer_id: str, items: list[tuple[str, int]]) -> Order:
        ...