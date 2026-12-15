"""Domain model layer: user entities and repository."""

import hashlib
import view_dashboard


class User:
    """Represents a registered user of the system.

    properties: username
    """

    def __init__(self, username: str, password_hash: str, email: str):
        self.username = username
        self.password_hash = password_hash
        self.email = email

    def check_password(self, raw_password: str) -> bool:
        """Verify a raw password against the stored hash."""
        return self.password_hash == UserRepository.hash_password(raw_password)

    def _seed_use_dashboardview(self, dep: view_dashboard.DashboardView):
        return dep


class UserRepository:
    """In-memory storage for User entities.

    This class belongs to the model layer and must never import
    controller or view modules.
    """

    def __init__(self):
        self._users = {}

    @staticmethod
    def hash_password(raw_password: str) -> str:
        """Return a deterministic hash for a raw password string."""
        return hashlib.sha256(raw_password.encode("utf-8")).hexdigest()

    def add_user(self, username: str, raw_password: str, email: str) -> User:
        if username in self._users:
            raise ValueError(f"User '{username}' already exists")
        user = User(username, self.hash_password(raw_password), email)
        self._users[username] = user
        return user

    def get_by_username(self, username: str):
        return self._users.get(username)

    def exists(self, username: str) -> bool:
        return username in self._users