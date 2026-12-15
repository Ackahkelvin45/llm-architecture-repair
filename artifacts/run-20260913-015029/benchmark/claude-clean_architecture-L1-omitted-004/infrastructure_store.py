from typing import Dict, Optional

from application_service import UserRepositoryInterface
from domain_entity import User, Email


class InMemoryUserRepository(UserRepositoryInterface):
    """In-memory adapter implementing the UserRepositoryInterface port.

    Suitable for tests and demos; a production system would replace this
    with, e.g., a SQL- or NoSQL-backed repository while keeping the same
    interface, so the application layer never changes.
    """

    def __init__(self):
        self._users_by_id: Dict[str, User] = {}

    def save(self, user: User) -> None:
        self._users_by_id[user.user_id] = user

    def get_by_username(self, username: str) -> Optional[User]:
        for user in self._users_by_id.values():
            if user.username == username:
                return user
        return None

    def get_by_email(self, email: Email) -> Optional[User]:
        for user in self._users_by_id.values():
            if user.email == email:
                return user
        return None