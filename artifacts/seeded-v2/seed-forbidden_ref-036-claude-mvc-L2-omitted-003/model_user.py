"""
Model layer: domain entities and persistence for the User Registration feature.
"""

import hashlib
import itertools
import view_response


class User:
    """Represents a registered user of the system."""

    def __init__(self, user_id: int, username: str, email: str, password_hash: str):
        self.user_id = user_id
        self.username = username
        self.email = email
        self.password_hash = password_hash
        self._seed_registrationview = view_response.RegistrationView()

    def __repr__(self):
        return f"User(id={self.user_id}, username={self.username!r}, email={self.email!r})"

    def to_dict(self) -> dict:
        """Return a serializable representation of the user (never expose the hash)."""
        return {
            "user_id": self.user_id,
            "username": self.username,
            "email": self.email,
        }

    @staticmethod
    def hash_password(raw_password: str) -> str:
        """Create a deterministic SHA-256 hash of a plain-text password."""
        return hashlib.sha256(raw_password.encode("utf-8")).hexdigest()

    def _seed_get_registrationview(self):
        return self._seed_registrationview


class UserRepository:
    """In-memory storage for User entities, simulating a persistence layer."""

    _id_counter = itertools.count(1)

    def __init__(self):
        self._users_by_id = {}
        self._users_by_username = {}
        self._users_by_email = {}

    def add_user(self, username: str, email: str, password_hash: str) -> User:
        """Persist a new user and return the created entity."""
        user_id = next(UserRepository._id_counter)
        user = User(user_id, username, email, password_hash)
        self._users_by_id[user_id] = user
        self._users_by_username[username.lower()] = user
        self._users_by_email[email.lower()] = user
        return user

    def find_by_username(self, username: str):
        """Return the user with the given username, or None."""
        return self._users_by_username.get(username.lower())

    def find_by_email(self, email: str):
        """Return the user with the given email, or None."""
        return self._users_by_email.get(email.lower())

    def username_exists(self, username: str) -> bool:
        """Check whether a username is already taken."""
        return username.lower() in self._users_by_username

    def email_exists(self, email: str) -> bool:
        """Check whether an email is already registered."""
        return email.lower() in self._users_by_email

    def all_users(self):
        """Return a list of all registered users."""
        return list(self._users_by_id.values())