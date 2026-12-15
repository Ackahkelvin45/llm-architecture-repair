"""In-memory adapters for the outbound ports.

Part of the 'adapters' role. Adapters may import ports, but core must not
import them.
"""

from ports_order_repository import OrderRepositoryPort
from ports_pricing import PricingPort


class InMemoryOrderRepository(OrderRepositoryPort):
    """Adapter storing orders in a plain dictionary held in memory."""

    def __init__(self) -> None:
        """Initialise an empty order table."""
        self._orders = {}

    def save(self, order_id: str, payload: dict) -> None:
        """Store a deep-ish copy of the payload under the order id."""
        self._orders[order_id] = dict(payload)

    def get(self, order_id: str):
        """Return a copy of the stored payload, or None if missing."""
        stored = self._orders.get(order_id)
        return dict(stored) if stored is not None else None

    def list_ids(self) -> list:
        """Return the list of stored order identifiers."""
        return list(self._orders.keys())


class StaticPricingCatalogue(PricingPort):
    """Adapter serving prices from a fixed in-memory catalogue."""

    def __init__(self, catalogue: "dict | None" = None) -> None:
        """Initialise the catalogue, defaulting to a small sample set."""
        self._catalogue = catalogue or {
            "SKU-COFFEE": 899,
            "SKU-MUG": 1250,
            "SKU-BEANS": 1499,
        }

    def price_cents_for(self, sku: str) -> int:
        """Return the unit price for a SKU, raising when unknown."""
        if sku not in self._catalogue:
            raise KeyError(f"unknown sku: {sku}")
        return self._catalogue[sku]

    def is_known(self, sku: str) -> bool:
        """Return True when the SKU exists in the catalogue."""
        return sku in self._catalogue