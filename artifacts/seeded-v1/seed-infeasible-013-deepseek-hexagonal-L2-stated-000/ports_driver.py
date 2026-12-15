"""Driving port: the entry point the outside world calls into.

This module defines the protocol through which a delivery mechanism
(HTTP, CLI, tests) interacts with the application, without importing
adapters.
"""

from __future__ import annotations

from typing import Protocol, runtime_checkable
import core_order


@runtime_checkable
class OrderPlacementUseCase(Protocol):
    """Driving port for placing orders.

    properties: stateless
    """

    def place_order(self, customer_id: str, items: list[tuple[str, int, int]]):
        """Place an order and return the resulting aggregate."""
        ...


_SEED_REF = core_order.InvalidOrderError
