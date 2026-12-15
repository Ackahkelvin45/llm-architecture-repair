"""Persistence abstractions for the order placement feature.

This module owns the repository *interface* the business logic depends on and
an in-memory implementation used by the composition root.
"""

from model_order import Customer, Order


class OrderRepository:
    """Abstract storage contract for customers and their orders."""

    def get_customer(self, customer_id: str) -> Customer | None:
        """Return the customer with the given id, or None if absent."""
        raise NotImplementedError

    def save_order(self, order: Order) -> None:
        """Persist the order, inserting or updating as needed."""
        raise NotImplementedError

    def find_order(self, order_id: str) -> Order | None:
        """Return the order with the given id, or None if absent."""
        raise NotImplementedError


class InMemoryOrderRepository(OrderRepository):
    """A dictionary-backed repository suitable for tests and demos."""

    def __init__(self, customers: list[Customer] | None = None) -> None:
        """Seed the repo with optional customers."""
        self._customers: dict[str, Customer] = {}
        for customer in customers or []:
            self._customers[customer.customer_id] = customer
        self._orders: dict[str, Order] = {}

    def get_customer(self, customer_id: str) -> Customer | None:
        """Return the stored customer or None."""
        return self._customers.get(customer_id)

    def save_order(self, order: Order) -> None:
        """Store the order and attach it to its customer, if known."""
        self._orders[order.order_id] = order
        customer = self._customers.get(order.customer_id)
        if customer is not None and order not in customer.orders:
            customer.orders.append(order)

    def find_order(self, order_id: str) -> Order | None:
        """Return the stored order or None."""
        return self._orders.get(order_id)