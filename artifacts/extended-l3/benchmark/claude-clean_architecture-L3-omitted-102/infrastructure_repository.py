"""In-memory infrastructure implementations of domain repositories.

These adapters fulfil the abstract contracts defined in
domain_repository.py using simple in-process data structures, useful
for tests and demos in place of a real database.
"""

import itertools

from domain_repository import OrderRepository, CustomerRepository
from domain_entity import Customer


class InMemoryOrderRepository(OrderRepository):
    """Stores Order aggregates in a process-local dictionary."""

    def __init__(self):
        self._orders = {}
        self._id_counter = itertools.count(1)

    def next_identity(self):
        return f"ORD-{next(self._id_counter):05d}"

    def save(self, order):
        self._orders[order.order_id] = order

    def get_by_id(self, order_id):
        return self._orders.get(order_id)


class InMemoryCustomerRepository(CustomerRepository):
    """Stores Customer entities in a process-local dictionary.

    Pre-seeded with a couple of demo customers for convenience.
    """

    def __init__(self):
        self._customers = {}
        self._seed()

    def _seed(self):
        for cid, name, email in [
            ("CUST-1", "Ada Lovelace", "ada@example.com"),
            ("CUST-2", "Alan Turing", "alan@example.com"),
        ]:
            self._customers[cid] = Customer(cid, name, email)

    def add(self, customer: Customer):
        self._customers[customer.customer_id] = customer

    def get_by_id(self, customer_id):
        return self._customers.get(customer_id)