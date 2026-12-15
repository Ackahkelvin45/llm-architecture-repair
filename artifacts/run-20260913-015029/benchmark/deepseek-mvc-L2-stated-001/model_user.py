"""Domain model for user accounts.

This module contains pure domain entities and repository interfaces.
It has no knowledge of the view or controller layers.
"""


class User:
    """A registered user entity.

    properties: authenticated
    """

    def __init__(self, user_id: str, email: str, password_hash: str) -> None:
        self.user_id = user_id
        self.email = email
        self.password_hash = password_hash
        self._authenticated = False

    @property
    def authenticated(self) -> bool:
        """Whether this user instance currently has a verified session."""
        return self._authenticated

    def mark_authenticated(self) -> None:
        """Flag this entity as authenticated."""
        self._authenticated = True

    def clear_authentication(self) -> None:
        """Revoke the authentication flag on this entity."""
        self._authenticated = False

    def verify_password(self, password_hash: str) -> bool:
        """Compare a supplied password hash with the stored one."""
        return self.password_hash == password_hash


class UserRepository:
    """Abstract storage contract for user entities."""

    def __init__(self) -> None:
        self._users = {}

    def save(self, user: User) -> None:
        """Persist a user entity."""
        self._users[user.user_id] = user

    def find_by_email(self, email: str):
        """Return the user matching an email address, or None."""
        for user in self._users.values():
            if user.email == email:
                return user
        return None

    def find_by_id(self, user_id: str):
        """Return the user matching an identifier, or None."""
        return self._users.get(user_id)