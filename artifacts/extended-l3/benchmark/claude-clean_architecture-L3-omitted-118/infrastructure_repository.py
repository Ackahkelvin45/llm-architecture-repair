from typing import Dict, List, Optional

from domain_entity import Order, Customer
from domain_repository import OrderRepositoryInterface, CustomerRepositoryInterface


class InMemoryOrderRepository(OrderRepositoryInterface):
    """In-memory implementation of the order repository, suitable for tests and demos."""

    def __init__(self):
        self._orders: Dict[str, Order] = {}

    def save(self, order: Order) -> None:
        self._orders[order.order_id] = order

    def get_by_id(self, order_id: str) -> Optional[Order]:
        return self._orders.get(order_id)

    def list_by_customer(self, customer_id: str) -> List[Order]:
        return [o for o in self._orders.values() if o.customer_id == customer_id]


class InMemoryCustomerRepository(CustomerRepositoryInterface):
    """In-memory implementation of the customer repository, suitable for tests and demos."""

    def __init__(self):
        self._customers: Dict[str, Customer] = {}

    def save(self, customer: Customer) -> None:
        self._customers[customer.customer_id] = customer

    def get_by_id(self, customer_id: str) -> Optional[Customer]:
        return self._customers.get(customer_id)