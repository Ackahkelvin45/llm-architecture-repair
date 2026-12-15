"""In-memory persistence adapters for the model layer."""

from model_user import UserRepository


class InMemoryUserStore(UserRepository):
    """A concrete user repository backed by an in-memory dictionary."""

    def __init__(self) -> None:
        super().__init__()

    def exists(self, email: str) -> bool:
        """Return True when a user with the given email is stored."""
        return self.find_by_email(email) is not None

    def count(self) -> int:
        """Number of users currently stored."""
        return len(self._users)