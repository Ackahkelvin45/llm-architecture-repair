"""Domain layer: ports (interfaces) that outward layers must implement."""

from abc import ABC, abstractmethod
from typing import Optional

from domain_entity import User


class UserRepositoryPort(ABC):
    """Port for user persistence, implemented by infrastructure.

    properties: external
    """

    @abstractmethod
    def find_by_email(self, email_value: str) -> Optional[User]:
        """Return a user by email or None."""

    @abstractmethod
    def save(self, user: User) -> None:
        """Persist the given user."""


class NotificationGatewayPort(ABC):
    """Port for sending notifications, implemented by infrastructure."""

    @abstractmethod
    def send_welcome(self, email_value: str, display_name: str) -> None:
        """Send a welcome message to a newly registered user."""