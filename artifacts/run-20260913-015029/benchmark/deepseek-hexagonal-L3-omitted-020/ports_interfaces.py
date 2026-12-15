"""Ports (interfaces) that the core exposes and requires."""

from abc import ABC, abstractmethod
from typing import List

from core_models import Order, Product


class ProductCatalogPort(ABC):
    """Driven port for looking up product information."""

    @abstractmethod
    def find_product(self, product_id: str) -> Product:
        """Return a product by id or raise LookupError."""


class OrderRepositoryPort(ABC):
    """Driven port for persisting and retrieving orders."""

    @abstractmethod
    def save(self, order: Order) -> None:
        """Persist an order."""

    @abstractmethod
    def find_by_id(self, order_id: str) -> Order:
        """Return an order by id or raise LookupError."""

    @abstractmethod
    def list_all(self) -> List[Order]:
        """Return every stored order."""


class OrderPlacementPort(ABC):
    """Driving port describing the order placement use case."""

    @abstractmethod
    def place_order(self, customer_id: str, items: List[dict]) -> str:
        """Place an order and return its new order id."""