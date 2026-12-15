"""Application layer: the OrderService use case orchestration.

This module coordinates domain objects and driven ports. It contains the
application-specific business rules for placing an order: validating the
customer exists, building the order aggregate, persisting it, and publishing
resulting events. It depends only on abstractions (ports), never on concrete
infrastructure.
"""

from __future__ import annotations

from typing import Any, Dict, List


class OrderService:
    """Application service that implements the 'place order' use case.

    The service is responsible for transactional consistency across the
    repositories and event bus it drives. All collaborators are injected as
    ports, keeping the application ring independent of infrastructure.
    """

    def __init__(
        self,
        customer_repository: Any,
        order_repository: Any,
        event_publisher: Any,
        order_factory: Any,
    ) -> None:
        """Wire the use case with its driven ports and domain factory.

        Args:
            customer_repository: Port used to look up customers.
            order_repository: Port used to persist orders.
            event_publisher: Port used to broadcast domain events.
            order_factory: Domain factory that constructs ``Order`` aggregates.
        """
        self._customer_repository = customer_repository
        self._order_repository = order_repository
        self._event_publisher = event_publisher
        self._order_factory = order_factory

    def place_order(self, customer_id: str, items: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Place an order for a customer with the supplied line items.

        Args:
            customer_id: Identifier of the customer placing the order.
            items: Raw line item mappings containing ``sku``, ``quantity``,
                and ``unit_price``.

        Returns:
            A mapping with the persisted ``order_id`` and computed ``total``.

        Raises:
            ValueError: If the customer does not exist or the order is empty.
        """
        customer = self._customer_repository.find_by_id(customer_id)
        if customer is None:
            raise ValueError(f"unknown customer: {customer_id}")

        order = self._order_factory.create(customer_id, items)
        order.confirm()

        self._order_repository.save(order)
        self._event_publisher.publish_all(order.pull_events())

        return {"order_id": order.order_id, "total": order.total}