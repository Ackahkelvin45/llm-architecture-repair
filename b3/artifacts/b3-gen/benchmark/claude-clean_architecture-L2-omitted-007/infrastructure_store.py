"""Infrastructure layer: concrete implementations of application ports.

These classes provide real (but simple, in-memory) technology choices
for persistence and password hashing. They depend on the application
layer's port definitions, never the other way around.
"""

import hashlib
import itertools

from application_ports import UserRepositoryPort, PasswordHasherPort


class InMemoryUserRepository(UserRepositoryPort):
    """A simple in-memory store for User entities, keyed by email."""

    def __init__(self):
        self._users_by_email = {}
        self._id_counter = itertools.count(1)

    def find_by_email(self, email):
        """Return the stored User for the given email, or None."""
        return self._users_by_email.get(email)

    def save(self, user):
        """Store the user in memory, indexed by its email address."""
        self._users_by_email[user.email] = user
        return user

    def next_id(self):
        """Return the next sequential integer id."""
        return next(self._id_counter)


class Sha256PasswordHasher(PasswordHasherPort):
    """Hashes passwords using SHA-256 from the standard library."""

    def hash(self, raw_password):
        """Return the hex-encoded SHA-256 digest of the raw password."""
        if not raw_password:
            raise ValueError("Password must not be empty.")
        digest = hashlib.sha256(raw_password.encode("utf-8")).hexdigest()
        return digest