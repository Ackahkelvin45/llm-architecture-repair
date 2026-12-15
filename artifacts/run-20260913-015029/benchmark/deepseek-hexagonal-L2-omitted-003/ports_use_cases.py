"""Inbound ports: the use-case contract exposed by the application core."""

from abc import ABC, abstractmethod

from core_models import User


class RegisterUserUseCasePort(ABC):
    """Inbound port for the user registration use case."""

    @abstractmethod
    def register(self, name: str, email: str) -> User:
        """Register a new user and return the created entity."""
        raise NotImplementedError