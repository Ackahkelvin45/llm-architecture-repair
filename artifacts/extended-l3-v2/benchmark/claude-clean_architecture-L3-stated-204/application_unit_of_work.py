"""Application layer unit of work interface defining the transactional
persistence boundary used by application services."""

from domain_repository import OrderRepository


class UnitOfWork:
    """Abstract unit of work interface providing atomic persistence scope
    for use cases without depending on any concrete infrastructure."""

    def __enter__(self):
        raise NotImplementedError

    def __exit__(self, exc_type, exc_val, exc_tb):
        raise NotImplementedError

    def commit(self):
        raise NotImplementedError

    def rollback(self):
        raise NotImplementedError

    @property
    def orders(self) -> OrderRepository:
        raise NotImplementedError