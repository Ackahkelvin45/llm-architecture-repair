from abc import ABC, abstractmethod


class User:
    """Domain entity representing a registered user.

    properties: immutable
    """

    def __init__(self, user_id: str, email: str, username: str):
        self.user_id = user_id
        self.email = email
        self.username = username

    def __repr__(self):
        return f"User(id={self.user_id}, email={self.email}, username={self.username})"


class RegistrationError(Exception):
    """Raised when a registration business rule is violated."""
    pass


class UserRepository(ABC):
    """Core-defined repository interface (outbound port) for persisting users.

    This interface is declared inside the core layer so that stateful
    adapters can depend on it directly without needing to import the
    separate ports layer.
    """

    @abstractmethod
    def find_by_email(self, email: str):
        raise NotImplementedError

    @abstractmethod
    def save(self, user: User) -> None:
        raise NotImplementedError