"""Unit of work implementation wired to the in-memory adapters."""

from __future__ import annotations

from typing import Optional

from application_service import CustomerRepository, OrderRepository, ProductCatalog
from application_unitofwork import UnitOfWork, UnitOfWorkFactory
from infrastructure_store import (
    InMemoryCustomerRepository,
    InMemoryDatabase,
    InMemoryOrderRepository,
    InMemoryProductCatalog,
)


class InMemoryUnitOfWork(UnitOfWork):
    """Transaction scope over the in-memory repositories.

    On successful exit staged orders are appended to the durable order log;
    on failure the staged state is discarded.
    """

    def __init__(self, database: InMemoryDatabase) -> None:
        self._db = database
        self.customers: CustomerRepository = InMemoryCustomerRepository(database)
        self.orders: InMemoryOrderRepository = InMemoryOrderRepository(database)
        self.catalog: ProductCatalog = InMemoryProductCatalog(database)
        self._entered = False

    def __enter__(self) -> "InMemoryUnitOfWork":
        """Start a transaction."""
        self._entered = True
        return self

    def __exit__(self, exc_type, exc, tb) -> None:
        """Commit on success, roll back when an exception occurred."""
        if exc_type is None:
            self.commit()
        else:
            self.rollback()
        self._entered = False

    def commit(self) -> None:
        """Publish staged orders to the durable log and clear the staging area."""
        pending = self.orders.pending()
        self._db.committed_orders.extend(pending)
        self.orders.clear_pending()

    def rollback(self) -> None:
        """Discard staged orders and any saved order records."""
        for order in self.orders.pending():
            self._db.orders.pop(order.identity.value, None)
        self.orders.clear_pending()


class InMemoryUnitOfWorkFactory(UnitOfWorkFactory):
    """Factory producing `InMemoryUnitOfWork` instances."""

    def __init__(self, database: Optional[InMemoryDatabase] = None) -> None:
        self.database = database or InMemoryDatabase()

    def create(self) -> UnitOfWork:
        """Return a new unit of work bound to the shared database."""
        return InMemoryUnitOfWork(self.database)

    def register_customer(self, customer_id) -> None:
        """Convenience seeding hook for the composition root and tests."""
        InMemoryCustomerRepository(self.database).register(customer_id)

    def register_product(self, product, price) -> None:
        """Convenience seeding hook for the composition root and tests."""
        InMemoryProductCatalog(self.database).register(product, price)