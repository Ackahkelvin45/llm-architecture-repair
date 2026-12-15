"""Presentation layer: request DTO helpers and validation.

Separating request shaping from the controller keeps the controller focused
on orchestration. This module provides small helpers that normalise inbound
payloads before they reach the application layer.
"""

from __future__ import annotations

from typing import Any, Dict, List


class OrderRequestParser:
    """Normalises raw order payloads into a canonical request mapping.

    The parser keeps presentation concerns (key naming, coercion) out of the
    application service and domain layers.
    """

    def parse(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        """Validate and normalise an inbound order payload.

        Args:
            payload: The raw request mapping.

        Returns:
            A canonical mapping with ``customer_id`` and ``items``.

        Raises:
            ValueError: If required keys are missing or malformed.
        """
        if "customer_id" not in payload:
            raise ValueError("missing field: customer_id")
        raw_items = payload.get("items")
        if not isinstance(raw_items, list) or not raw_items:
            raise ValueError("field 'items' must be a non-empty list")
        items: List[Dict[str, Any]] = []
        for raw in raw_items:
            if not isinstance(raw, dict):
                raise ValueError("each item must be a mapping")
            items.append(
                {
                    "sku": str(raw["sku"]),
                    "quantity": int(raw["quantity"]),
                    "unit_price": float(raw["unit_price"]),
                }
            )
        return {"customer_id": str(payload["customer_id"]), "items": items}