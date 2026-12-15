"""Outbound port for resolving product prices.

Part of the 'ports' role. This module must not import core or adapters.
"""

from abc import ABC, abstractmethod


class PricingPort(ABC):
    """Outbound port used to look up the unit price of a SKU."""

    @abstractmethod
    def price_cents_for(self, sku: str) -> int:
        """Return the current unit price in cents for a SKU."""

    @abstractmethod
    def is_known(self, sku: str) -> bool:
        """Return True when the SKU exists in the pricing catalogue."""