"""Persistence abstraction (part of the model layer) for users."""


class UserRepository:
    """In-memory store that behaves like a user repository."""

    def __init__(self):
        self._by_id = {}
        self._by_email = {}

    def save(self, user):
        """Persist a user, indexing it by id and email."""
        self._by_id[user.user_id] = user
        self._by_email[user.email] = user
        return user

    def find_by_email(self, email):
        """Return the user with the given email, or None."""
        return self._by_email.get((email or "").strip().lower())

    def find_by_id(self, user_id):
        """Return the user with the given id, or None."""
        return self._by_id.get(user_id)

    def list_all(self):
        """Return every stored user."""
        return list(self._by_id.values())