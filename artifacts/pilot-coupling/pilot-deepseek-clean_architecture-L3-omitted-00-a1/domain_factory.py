"""Domain layer: factory that assembles Order aggregates from raw input.

Keeping construction in a dedicated factory keeps the ``OrderService`` free
of low-level parsing concerns and centralises the mapping from transport
shapes to domain objects.
"""

from __future__ import annotations

import uuid
from typing import Any, Dict, List

from domain_entity import Order, OrderLine


class OrderFactory:
    """Builds ``Order`` aggregates from raw line-item dictionaries.

    The factory owns identifier generation and the translation of raw item
    mappings into validated ``OrderLine`` value objects.
    """

    def create(self, customer_id: str, raw_items: List[Dict[str, Any]]) -> Order:
        """Create a new draft ``Order`` for the given customer.

        Args:
            customer_id: Identifier of the customer placing the order.
            raw_items: Mappings containing ``sku``, ``quantity`` and
                ``unit_price``.

        Returns:
            A new draft ``Order`` aggregate.

        Raises:
            ValueError: If the item list is empty or malformed.
        """
        if not raw_items:
            raise ValueError("at least one item is required")
        lines = [
            OrderLine(
                sku=item["sku"],
                quantity=int(item["quantity"]),
                unit_price=float(item["unit_price"]),
            )
            for item in raw_items
        ]
        return Order(
            order_id=str(uuid.uuid4()),
            customer_id=customer_id,
            lines=lines,
        )