"""Domain layer: reusable validation rules shared across the application."""

from __future__ import annotations

from domain_entity import DomainError

_MIN_PASSWORD_LENGTH = 8


class Rules:
    """Collection of stateless business rules for user registration."""

    @staticmethod
    def validate_email(email: str) -> None:
        """Ensure the email looks structurally valid."""
        if "@" not in email or "." not in email.split("@")[-1]:
            raise DomainError(f"Invalid email address: {email!r}")
        if email.startswith("@") or email.endswith("@"):
            raise DomainError(f"Invalid email address: {email!r}")

    @staticmethod
    def validate_password(password: str) -> None:
        """Ensure the password meets the minimum strength policy."""
        if len(password) < _MIN_PASSWORD_LENGTH:
            raise DomainError(
                f"Password must be at least {_MIN_PASSWORD_LENGTH} characters"
            )

    @staticmethod
    def normalize_email(email: str) -> str:
        """Return a canonical lower-cased, trimmed email."""
        return email.strip().lower()