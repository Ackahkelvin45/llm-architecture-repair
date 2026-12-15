"""Model layer: defines the core User entity and related domain exceptions."""

import hashlib
import time


class UserValidationError(Exception):
    """Raised when user data fails validation rules."""
    pass


class User:
    """Represents a registered user in the system.

    This is a plain domain entity holding user data. It contains no
    persistence or business-rule logic beyond simple invariants.
    """

    def __init__(self, user_id, username, email, password_hash):
        self.user_id = user_id
        self.username = username
        self.email = email
        self.password_hash = password_hash
        self.created_at = time.time()

    @staticmethod
    def hash_password(raw_password):
        """Return a deterministic hash for the given raw password."""
        return hashlib.sha256(raw_password.encode("utf-8")).hexdigest()

    def to_dict(self):
        """Serialize the user entity to a plain dictionary (no password hash)."""
        return {
            "user_id": self.user_id,
            "username": self.username,
            "email": self.email,
            "created_at": self.created_at,
        }

    def __repr__(self):
        return f"User(id={self.user_id}, username={self.username!r}, email={self.email!r})"