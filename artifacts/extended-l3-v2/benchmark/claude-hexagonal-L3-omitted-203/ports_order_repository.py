from abc import ABC, abstractmethod


class OrderRepositoryPort(ABC):
    """Port describing the persistence operations required by the core for orders."""

    @abstractmethod
    def next_identity(self):
        raise NotImplementedError

    @abstractmethod
    def save(self, order):
        raise NotImplementedError

    @abstractmethod
    def find_by_id(self, order_id):
        raise NotImplementedError