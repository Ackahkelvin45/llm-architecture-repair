from abc import ABC, abstractmethod


class OrderRepositoryPort(ABC):
    """Abstract port describing persistence operations required for Order aggregates."""

    @abstractmethod
    def next_identity(self):
        raise NotImplementedError

    @abstractmethod
    def save(self, order):
        raise NotImplementedError

    @abstractmethod
    def get(self, order_id):
        raise NotImplementedError