"""Business logic service for user registration."""

import hashlib

from model_store import UserStore


class RegistrationService:
    """Coordinates validation and persistence for new user registration."""

    def __init__(self, store):
        """Store the user store dependency used for persistence."""
        self._store = store

    @staticmethod
    def _hash_password(password):
        """Return a deterministic hash for the given password."""
        return hashlib.sha256(password.encode("utf-8")).hexdigest()

    def register_user(self, username, email, password):
        """Register a user, returning the created entity or raising on error."""
        if not password or len(password) < 8:
            raise ValueError("Password must be at least 8 characters")
        password_hash = self._hash_password(password)
        return self._store.add_user(username, email, password_hash)

    def list_users(self):
        """Return all registered users."""
        return self._store.all_users()