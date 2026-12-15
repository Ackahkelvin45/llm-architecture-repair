"""Infrastructure module providing an in-memory unit of work implementation."""

from application_unit_of_work import UnitOfWork
from infrastructure_repository import InMemoryOrderRepository


class InMemoryUnitOfWork(UnitOfWork):
    """Concrete unit of work implementation backed by in-memory repositories,
    providing a transactional persistence boundary for application services."""

    def __init__(self, order_repository: InMemoryOrderRepository):
        self._orders = order_repository
        self._committed = False

    def __enter__(self):
        self._committed = False
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        if exc_type is not None and not self._committed:
            self.rollback()
        return False

    @property
    def orders(self):
        return self._orders

    def commit(self):
        self._committed = True

    def rollback(self):
        self._committed = False