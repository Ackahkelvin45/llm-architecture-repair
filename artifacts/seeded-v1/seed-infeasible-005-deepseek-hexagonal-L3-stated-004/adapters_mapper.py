"""Adapter mapping stored records to and from core entities.

Imports the core entities module (allowed for adapters) but not the
ports layer, honouring the stateful-adapter rule.
"""

from __future__ import annotations

from typing import Any, Dict

from core_entities import core_Product


class adapters_ProductMapper:
    """Concrete conversion between record dictionaries and core products."""

    def to_core(self, record: Dict) -> core_Product:
        """Build a core product from a stored record."""
        return core_Product(
            sku=record["sku"],
            name=record["name"],
            unit_price=float(record["unit_price"]),
            stock=int(record["stock"]),
        )

    def from_core(self, product: core_Product) -> Dict[str, Any]:
        """Flatten a core product into a storable record."""
        return {
            "sku": product.sku,
            "name": product.name,
            "unit_price": product.unit_price,
            "stock": product.stock,
        }