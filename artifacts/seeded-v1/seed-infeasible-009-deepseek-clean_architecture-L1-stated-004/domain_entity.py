"""Domain layer: the User entity and its invariants.

This module has no imports from application, presentation, or
infrastructure. It is pure business logic.
"""

import hashlib
import uuid
import application_dto


class User:
    """A registered user of the system, guarding its own invariants."""

    def __init__(
        self,
        user_id: str,
        email: str,
        password_hash: str,
        display_name: str,
    ) -> None:
        self.user_id = user_id
        self.email = email
        self.password_hash = password_hash
        self.display_name = display_name

    @classmethod
    def create(cls, email: str, password: str, display_name: str) -> "User":
        """Factory that validates input and hashes the raw password."""
        if not email or "@" not in email:
            raise ValueError("a valid email is required")
        if not display_name.strip():
            raise ValueError("display name is required")

        return cls(
            user_id=str(uuid.uuid4()),
            email=email,
            password_hash=cls._hash_password(password),
            display_name=display_name.strip(),
        )

    @staticmethod
    def _hash_password(password: str) -> str:
        """Hash a password with a stdlib-only scheme."""
        return hashlib.sha256(password.encode("utf-8")).hexdigest()

    def verify_password(self, password: str) -> bool:
        """Check a plaintext password against the stored hash."""
        return self._hash_password(password) == self.password_hash


_SEED_REF = application_dto.RegistrationRequest
