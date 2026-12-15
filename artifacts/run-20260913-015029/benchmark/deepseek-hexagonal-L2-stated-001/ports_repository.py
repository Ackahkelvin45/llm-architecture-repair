"""Driven (outbound) ports describing persistence and notification needs.

Ports are owned by the application/domain side and deliberately import
neither core nor adapters.
"""

from __future__ import annotations

from typing import Protocol, runtime_checkable


@runtime_checkable
class OrderRepositoryPort(Protocol):
    """An outbound port for persisting orders."""

    def save(self, order_id: str, customer_id: str, total_cents: int, status: str) -> None:
        ...

    def load(self, order_id: str) -> dict | None:
        ...


@runtime_checkable
class NotificationPort(Protocol):
    """An outbound port for emitting customer notifications."""

    def notify(self, customer_id: str, message: str) -> None:
        ...