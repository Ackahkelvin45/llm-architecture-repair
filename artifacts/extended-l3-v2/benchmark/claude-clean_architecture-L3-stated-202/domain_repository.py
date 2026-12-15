"""Domain-level repository port for persisting order aggregates."""

from abc import ABC, abstractmethod

from domain_entity import Order


class OrderRepositoryInterface(ABC):
    """Abstract persistence port for storing and retrieving Order aggregates."""

    @abstractmethod
    def save(self, order: Order) -> None:
        raise NotImplementedError

    @abstractmethod
    def get(self, order_id: str) -> Order:
        raise NotImplementedError