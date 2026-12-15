"""Domain repository interface module defining persistence abstractions."""

from domain_entities import Order


class OrderRepository:
    """Abstract repository interface for persisting Order aggregates."""

    def next_identity(self):
        raise NotImplementedError

    def get(self, order_id) -> Order:
        raise NotImplementedError

    def save(self, order: Order):
        raise NotImplementedError