"""Infrastructure layer: in-memory repository adapters.

These adapters implement the application ports using a simple in-process
store. They contain no business rules; they only translate between the
application's calls and the storage mechanism.
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional

from application_port import CustomerRepositoryPort, OrderRepositoryPort


class InMemoryCustomerRepository(CustomerRepositoryPort):
    """In-memory implementation of the customer repository port.

    Customers are plain dictionaries seeded at construction time. The adapter
    is intentionally minimal so it can be swapped for a database adapter.
    """

    def __init__(self, customers: Optional[List[Dict[str, Any]]] = None) -> None:
        """Seed the repository.

        Args:
            customers: Optional list of customer mappings to load.
        """
        self._customers: Dict[str, Dict[str, Any]] = {
            customer["id"]: customer for customer in (customers or [])
        }

    def find_by_id(self, customer_id: str) -> Optional[Dict[str, Any]]:
        """Return the customer mapping for the id, or ``None``."""
        return self._customers.get(customer_id)


class InMemoryOrderRepository(OrderRepositoryPort):
    """In-memory implementation of the order repository port.

    Stores aggregates in a dictionary keyed by order id. The same adapter
    serves both save and lookup operations for the use case.
    """

    def __init__(self) -> None:
        """Initialise an empty order store."""
        self._orders: Dict[str, Any] = {}

    def save(self, order: Any) -> None:
        """Store or replace the given order aggregate."""
        self._orders[order.order_id] = order

    def find_by_id(self, order_id: str) -> Optional[Any]:
        """Return the stored aggregate for the id, or ``None``."""
        return self._orders.get(order_id)

    def all_orders(self) -> Dict[str, Any]:
        """Return the raw backing store for inspection and testing."""
        return dict(self._orders)