"""Domain-level ports (abstract interfaces) that outer layers must implement.

These interfaces belong to the domain because the domain defines what it
needs from persistence and external systems, without knowing how those
needs are fulfilled.
"""

from abc import ABC, abstractmethod

from domain_entity import User


class UserRepository(ABC):
    """Abstract repository port for persisting and retrieving users.

    properties: port
    """

    @abstractmethod
    def get_by_email(self, email: str):
        raise NotImplementedError

    @abstractmethod
    def save(self, user: User) -> None:
        raise NotImplementedError


class NotificationGateway(ABC):
    """Abstract gateway port representing an external notification system.

    properties: external
    """

    @abstractmethod
    def send_welcome_message(self, user: User) -> None:
        raise NotImplementedError