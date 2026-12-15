"""In-memory unit of work implementation coordinating repository transactions."""

from application_interfaces import UnitOfWorkInterface
from infrastructure_repository import InMemoryOrderRepository


class InMemoryUnitOfWork(UnitOfWorkInterface):
    """Concrete unit of work managing commit and rollback for in-memory storage."""

    def __init__(self, repository: InMemoryOrderRepository):
        self.orders = repository
        self._committed = False

    def __enter__(self) -> "InMemoryUnitOfWork":
        self._committed = False
        return self

    def __exit__(self, exc_type, exc_val, exc_tb) -> None:
        if exc_type is not None:
            self.rollback()

    def commit(self) -> None:
        self._committed = True

    def rollback(self) -> None:
        self._committed = False