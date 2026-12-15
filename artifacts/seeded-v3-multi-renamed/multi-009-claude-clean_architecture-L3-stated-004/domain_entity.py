"""Domain layer: core entities and repository/gateway interfaces.

This module intentionally has zero dependencies on outer layers.
"""
from abc import ABC, abstractmethod
from dataclasses import dataclass
from datetime import datetime


@dataclass
class User:
    """Domain entity representing a registered user.

    Pure data holder with no framework or infrastructure dependencies.
    """
    user_id: str
    username: str
    email: str
    created_at: datetime


class UserRepository(ABC):
    """Abstract repository interface for persisting User entities.

    Declared in the domain layer so outer layers (infrastructure)
    depend inward on this contract, not the other way around.
    """

    @abstractmethod
    def save(self, user: User) -> None:
        """Persist the given user."""
        raise NotImplementedError

    @abstractmethod
    def find_by_username(self, username: str):
        """Return a User with the given username, or None."""
        raise NotImplementedError


class EmailGateway(ABC):
    """Abstract gateway used to send external notification emails.

    properties: external
    """

    @abstractmethod
    def send_welcome_email(self, user: User) -> None:
        """Send a welcome email to the newly registered user."""
        raise NotImplementedError