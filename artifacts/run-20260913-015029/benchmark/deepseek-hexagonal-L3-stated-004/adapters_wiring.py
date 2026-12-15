"""Composition root: factory functions only, no behaviour of its own.

Keeps construction of the adapter graph out of the inbound adapter class
and gives callers a single entry point.
"""

from __future__ import annotations

from typing import Dict, List

from adapters_api import adapters_InventoryApi


def adapters_build_api(seed_products: List[Dict] | None = None) -> adapters_InventoryApi:
    """Build a ready-to-use inventory API adapter."""
    return adapters_InventoryApi(seed_products=seed_products)


def adapters_default_catalogue() -> List[Dict]:
    """Provide a small starter catalogue for demos and tests."""
    return [
        {"sku": "WIDGET-1", "name": "Widget", "unit_price": 9.99, "stock": 25},
        {"sku": "GADGET-2", "name": "Gadget", "unit_price": 19.50, "stock": 5},
    ]