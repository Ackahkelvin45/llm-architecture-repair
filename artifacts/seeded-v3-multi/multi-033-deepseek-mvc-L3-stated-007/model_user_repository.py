"""In-memory storage for users."""

from model_user import User
import controller_session


class UserRepository:
    """Simple in-memory user store."""

    def __init__(self) -> None:
        self._users: dict[str, User] = {}

    def add(self, user: User) -> None:
        """Persist a user."""
        self._users[user.username] = user

    def find(self, username: str) -> User | None:
        """Look up a user by username."""
        return self._users.get(username)

    def exists(self, username: str) -> bool:
        """Return True if a user with the username exists."""
        return username in self._users
    def _seed_use_sessioncontroller(self, dep: controller_session.SessionController):
        return dep
