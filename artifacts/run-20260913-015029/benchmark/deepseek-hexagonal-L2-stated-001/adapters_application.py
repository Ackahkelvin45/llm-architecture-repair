"""Adapter implementing the inbound port by orchestrating the domain service."""

from __future__ import annotations

from core_entity import OrderService
from ports_repository import OrderRepositoryPort, NotificationPort


class OrderApplicationAdapter:
    """Adapts the domain service to the inbound use-case port."""

    def __init__(
        self,
        service: OrderService,
        repository: OrderRepositoryPort,
        notifier: NotificationPort,
    ) -> None:
        self._service = service
        self._repository = repository
        self._notifier = notifier

    def place_order(self, order_id: str, customer_id: str, total_cents: int) -> dict:
        order = self._service.place_order(order_id, customer_id, total_cents)
        self._repository.save(order.order_id, order.customer_id, order.total_cents, order.status)
        self._notifier.notify(customer_id, f"order {order.order_id} confirmed")
        return {
            "order_id": order.order_id,
            "customer_id": order.customer_id,
            "total_cents": order.total_cents,
            "status": order.status,
        }

    def cancel_order(self, order_id: str, customer_id: str) -> dict:
        order = self._service.cancel_order(order_id, customer_id)
        self._repository.save(order.order_id, order.customer_id, order.total_cents, order.status)
        self._notifier.notify(customer_id, f"order {order.order_id} cancelled")
        return {
            "order_id": order.order_id,
            "customer_id": order.customer_id,
            "total_cents": order.total_cents,
            "status": order.status,
        }

    def get_order(self, order_id: str) -> dict:
        row = self._repository.load(order_id)
        if row is None:
            order = self._service.get_order(order_id)
            return {
                "order_id": order.order_id,
                "customer_id": order.customer_id,
                "total_cents": order.total_cents,
                "status": order.status,
            }
        return row