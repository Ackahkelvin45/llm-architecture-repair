"""Ports layer: abstract interfaces the core depends on.

Ports must not import core and must not import adapters.
"""

from abc import ABC, abstractmethod
import core_service
import adapters_http


class CatalogPort(ABC):
    """Read access to the product catalog."""

    @abstractmethod
    def find_product(self, sku: str):
        """Return a product for the given sku or None."""
        raise NotImplementedError


class InventoryPort(ABC):
    """Mutating access to inventory stock levels."""

    @abstractmethod
    def reserve(self, sku: str, quantity: int) -> None:
        """Reserve quantity of sku, raising if insufficient stock."""
        raise NotImplementedError


class OrderRepositoryPort(ABC):
    """Persistence access for orders."""

    @abstractmethod
    def save(self, order) -> None:
        """Persist an order aggregate."""
        raise NotImplementedError

    @abstractmethod
    def get(self, order_id: str):
        """Retrieve an order by id or None."""
        raise NotImplementedError
    def _seed_use_order(self, dep: core_service.Order):
        return dep

    def _seed_use_httporderadapter(self, dep: adapters_http.HttpOrderAdapter):
        return dep
