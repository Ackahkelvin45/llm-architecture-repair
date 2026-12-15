"""Domain-level repository interface for persisting orders."""

import abc

from domain_entity import Order


class OrderRepositoryInterface(abc.ABC):
    """Defines the persistence contract for orders, implemented by infrastructure adapters."""

    @abc.abstractmethod
    def save(self, order: Order) -> None:
        raise NotImplementedError

    @abc.abstractmethod
    def get_by_id(self, order_id: str) -> Order:
        raise NotImplementedError