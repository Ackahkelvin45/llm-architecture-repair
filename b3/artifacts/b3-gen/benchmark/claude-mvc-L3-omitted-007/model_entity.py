"""Domain entity module for the user registration feature."""

import hashlib
import uuid


class User:
    """Represents a registered user and encapsulates password hashing logic."""

    def __init__(self, user_id: str, username: str, email: str, password_hash: str):
        self.user_id = user_id
        self.username = username
        self.email = email
        self.password_hash = password_hash

    @staticmethod
    def hash_password(raw_password: str) -> str:
        """Hash a raw password using SHA-256 with a static salt (demo only)."""
        salted = f"mvc-salt:{raw_password}"
        return hashlib.sha256(salted.encode("utf-8")).hexdigest()

    @classmethod
    def create(cls, username: str, email: str, raw_password: str) -> "User":
        """Factory method that builds a new User with a hashed password."""
        user_id = str(uuid.uuid4())
        password_hash = cls.hash_password(raw_password)
        return cls(user_id, username, email, password_hash)

    def verify_password(self, raw_password: str) -> bool:
        """Check whether the given raw password matches the stored hash."""
        return self.password_hash == self.hash_password(raw_password)

    def to_dict(self) -> dict:
        """Serialize the entity into a plain dictionary (no sensitive data)."""
        return {
            "user_id": self.user_id,
            "username": self.username,
            "email": self.email,
        }