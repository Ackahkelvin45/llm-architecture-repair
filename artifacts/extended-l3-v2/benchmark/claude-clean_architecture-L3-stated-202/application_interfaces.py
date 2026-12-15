"""Interfaces the application layer depends upon but never implements itself."""

from abc import ABC, abstractmethod

from domain_repository import OrderRepositoryInterface


class UnitOfWorkInterface(ABC):
    """Abstract transactional boundary that controls repository commit and rollback."""

    orders: OrderRepositoryInterface

    @abstractmethod
    def __enter__(self) -> "UnitOfWorkInterface":
        raise NotImplementedError

    @abstractmethod
    def __exit__(self, exc_type, exc_val, exc_tb) -> None:
        raise NotImplementedError

    @abstractmethod
    def commit(self) -> None:
        raise NotImplementedError

    @abstractmethod
    def rollback(self) -> None:
        raise NotImplementedError