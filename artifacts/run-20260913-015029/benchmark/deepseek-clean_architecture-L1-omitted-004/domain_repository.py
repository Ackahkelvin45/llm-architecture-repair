"""Domain layer: repository interface (port) expressed purely in domain terms."""

from abc import ABC, abstractmethod

from domain_entity import Order


class OrderRepository(ABC):
    """Abstract persistence port for Order aggregates.

    Concrete storage lives in the infrastructure layer; the domain only
    depends on this abstraction.
    """

    @abstractmethod
    def save(self, order: Order) -> None:
        """Persist or update the given order."""
        raise NotImplementedError

    @abstractmethod
    def get(self, order_id: str) -> Order:
        """Retrieve an order by id, raising if it does not exist."""
        raise NotImplementedError