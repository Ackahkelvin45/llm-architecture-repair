from abc import ABC, abstractmethod
from domain_entity import User


class UserRepository(ABC):
    """Abstract repository interface for persisting and retrieving User entities.

    This interface belongs to the domain layer and defines the contract
    that outer layers (infrastructure) must fulfil in order to persist
    domain entities without the domain depending on concrete storage.
    """

    @abstractmethod
    def find_by_email(self, email):
        raise NotImplementedError

    @abstractmethod
    def save(self, user: User):
        raise NotImplementedError


class NotificationGateway(ABC):
    """Abstract gateway interface for dispatching external notifications.

    properties: external
    """

    @abstractmethod
    def send_welcome_email(self, email, username):
        raise NotImplementedError