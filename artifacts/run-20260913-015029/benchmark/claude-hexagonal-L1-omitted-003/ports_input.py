"""Inbound port definitions for the Hexagonal Architecture.

Inbound (driving) ports define the contract that primary/driving adapters
(e.g. an API layer) use to invoke the application core.
"""

from abc import ABC, abstractmethod


class RegistrationInputPort(ABC):
    """Abstract inbound port for the user registration use case."""

    @abstractmethod
    def register_user(self, username: str, email: str):
        """Register a new user and return the created domain entity."""
        raise NotImplementedError