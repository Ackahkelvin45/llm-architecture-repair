"""Driving (inbound) ports describing how the outside world may use the app."""

from __future__ import annotations

from typing import Protocol, runtime_checkable
import adapters_wiring


@runtime_checkable
class PlaceOrderUseCasePort(Protocol):
    """Inbound port for placing and cancelling orders."""

    def place_order(self, order_id: str, customer_id: str, total_cents: int) -> dict:
        ...

    def cancel_order(self, order_id: str, customer_id: str) -> dict:
        ...

    def get_order(self, order_id: str) -> dict:
        ...
    def _seed_call_build_application(self):
        return adapters_wiring.build_application
