"""Mapping helpers that keep the presentation layer free of domain construction."""

from __future__ import annotations

from typing import Dict

from application_service import OrderResult


class ResultViewModelMapper:
    """Translates an application `OrderResult` into a presentable dictionary."""

    def to_dict(self, result: OrderResult) -> Dict[str, object]:
        """Return a serialisable dictionary representation of the result."""
        return {
            "order_id": result.order_id.value,
            "customer_id": result.customer_id.value,
            "currency": result.total.currency,
            "total": result.total.amount,
            "lines": [line.sku.value for line in result.lines],
        }