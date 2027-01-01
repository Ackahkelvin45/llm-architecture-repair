"""Domain model module: in-memory persistence for User entities."""

from model_user import User


class UserRepository:
    """Stores and retrieves User entities.

    Acts as the persistence boundary of the model layer. In a real
    system this would talk to a database; here it uses an in-memory
    dictionary to keep the example self-contained.
    """

    def __init__(self):
        self._users_by_email = {}
        self._next_id = 1

    def exists_by_email(self, email: str) -> bool:
        """Return True if a user with the given email already exists."""
        return email in self._users_by_email

    def save(self, username: str, email: str, password_hash: str) -> User:
        """Persist a new user and return the created entity."""
        user = User(
            user_id=self._next_id,
            username=username,
            email=email,
            password_hash=password_hash,
        )
        self._users_by_email[email] = user
        self._next_id += 1
        return user

    def find_by_email(self, email: str):
        """Return the User with the given email, or None."""
        return self._users_by_email.get(email)

    def all_users(self):
        """Return a list of all stored users."""
        return list(self._users_by_email.values())