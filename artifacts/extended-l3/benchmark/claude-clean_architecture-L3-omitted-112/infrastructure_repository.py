"""Concrete repository implementations backed by the in-memory data store."""
from typing import Optional

from domain_entity import Order, Customer
from domain_repository import OrderRepository, CustomerRepository
from infrastructure_store import InMemoryDataStore


class InMemoryOrderRepository(OrderRepository):
    """Order persistence implementation backed by InMemoryDataStore."""

    TABLE = "orders"

    def __init__(self, store: InMemoryDataStore):
        self._store = store

    def save(self, order: Order) -> None:
        self._store.put(self.TABLE, order.order_id, order)

    def get_by_id(self, order_id: str) -> Optional[Order]:
        return self._store.get(self.TABLE, order_id)

    def delete(self, order_id: str) -> None:
        self._store.delete(self.TABLE, order_id)


class InMemoryCustomerRepository(CustomerRepository):
    """Customer persistence implementation backed by InMemoryDataStore."""

    TABLE = "customers"

    def __init__(self, store: InMemoryDataStore):
        self._store = store

    def get_by_id(self, customer_id: str) -> Optional[Customer]:
        return self._store.get(self.TABLE, customer_id)

    def save(self, customer: Customer) -> None:
        self._store.put(self.TABLE, customer.customer_id, customer)