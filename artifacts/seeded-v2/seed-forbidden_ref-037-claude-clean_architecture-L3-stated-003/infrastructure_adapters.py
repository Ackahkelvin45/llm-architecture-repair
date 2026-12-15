"""Infrastructure layer: concrete adapters implementing domain ports."""

from typing import Dict, Optional

from domain_entity import User
from domain_repository import UserRepositoryInterface, EmailGatewayInterface


class InMemoryUserRepository(UserRepositoryInterface):
    """Concrete in-memory implementation of the user repository port.

    properties: persistence_adapter
    """

    def __init__(self) -> None:
        self._storage: Dict[str, User] = {}

    def find_by_email(self, email: str) -> Optional[User]:
        for user in self._storage.values():
            if user.email == email:
                return user
        return None

    def save(self, user: User) -> None:
        self._storage[user.user_id] = user


class ConsoleEmailGateway(EmailGatewayInterface):
    """Concrete adapter that simulates sending email through an external
    provider by printing to the console.

    properties: external
    """

    def send_welcome_email(self, user: User) -> None:
        print(f"[ConsoleEmailGateway] Sending welcome email to {user.email}")