from abc import ABC, abstractmethod

from domain_entity import User


class UserRepository(ABC):
    """Repository port defined by the domain layer for user persistence.

    Concrete persistence mechanisms must implement this interface so
    that inner layers never depend on outer, technology-specific code.
    """

    @abstractmethod
    def get_by_username(self, username: str):
        raise NotImplementedError

    @abstractmethod
    def save(self, user: User) -> None:
        raise NotImplementedError

    @abstractmethod
    def next_identity(self) -> int:
        raise NotImplementedError


class EmailGateway(ABC):
    """Port for an external email delivery system.

    properties: external
    """

    @abstractmethod
    def send_welcome_email(self, user: User) -> None:
        raise NotImplementedError