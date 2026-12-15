from typing import Optional, Dict, List
from domain_repositories import OrderRepository, CustomerRepository
from domain_entities import Order, Customer


class InMemoryOrderRepository(OrderRepository):
    """In-memory implementation of the OrderRepository port, useful for tests and demos."""

    def __init__(self):
        self._store: Dict[str, Order] = {}

    def save(self, order: Order) -> None:
        self._store[order.order_id] = order

    def get_by_id(self, order_id: str) -> Optional[Order]:
        return self._store.get(order_id)

    def list_by_customer(self, customer_id: str) -> List[Order]:
        return [o for o in self._store.values() if o.customer_id == customer_id]


class InMemoryCustomerRepository(CustomerRepository):
    """In-memory implementation of the CustomerRepository port, useful for tests and demos."""

    def __init__(self):
        self._store: Dict[str, Customer] = {}

    def save(self, customer: Customer) -> None:
        self._store[customer.customer_id] = customer

    def get_by_id(self, customer_id: str) -> Optional[Customer]:
        return self._store.get(customer_id)