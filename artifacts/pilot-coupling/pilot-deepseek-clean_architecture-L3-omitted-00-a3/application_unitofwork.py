"""Unit of work abstractions shared by application and infrastructure layers."""

from __future__ import annotations

from typing import Protocol

from application_service import (
    CustomerRepository,
    OrderRepository,
    ProductCatalog,
)


class UnitOfWork(Protocol):
    """Transactional boundary coordinating the outbound repositories."""

    customers: CustomerRepository
    orders: OrderRepository
    catalog: ProductCatalog

    def __enter__(self) -> "UnitOfWork":
        """Begin a transaction and return the unit of work."""

    def __exit__(self, exc_type, exc, tb) -> None:
        """Commit on success, roll back when an exception propagated."""

    def commit(self) -> None:
        """Flush pending changes."""

    def rollback(self) -> None:
        """Discard pending changes."""


class UnitOfWorkFactory(Protocol):
    """Creates fresh units of work, typically scoped per request."""

    def create(self) -> UnitOfWork:
        """Return a unit of work ready to be entered."""