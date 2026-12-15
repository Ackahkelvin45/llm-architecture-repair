"""Repository interfaces (ports) owned by the domain layer.

Infrastructure implementations must conform to these abstract
contracts. The domain and application layers depend only on these
abstractions, never on concrete infrastructure classes.
"""

from abc import ABC, abstractmethod


class OrderRepository(ABC):
    """Abstract persistence contract for Order aggregates."""

    @abstractmethod
    def next_identity(self):
        """Generate a new unique identifier for an Order."""

    @abstractmethod
    def save(self, order):
        """Persist (create or update) an Order."""

    @abstractmethod
    def get_by_id(self, order_id):
        """Retrieve an Order by its identifier, or None."""


class CustomerRepository(ABC):
    """Abstract persistence contract for Customer entities."""

    @abstractmethod
    def get_by_id(self, customer_id):
        """Retrieve a Customer by its identifier, or None."""