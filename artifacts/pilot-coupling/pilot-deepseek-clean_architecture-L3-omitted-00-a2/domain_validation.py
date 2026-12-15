"""Domain layer: value validation rules for user attributes."""

import re


class UsernameValidator:
    """Validates usernames against the domain rules."""

    _PATTERN = re.compile(r"^[a-zA-Z0-9_]{3,20}$")

    def is_valid(self, username: str) -> bool:
        """Return True when the username satisfies the rules."""
        return bool(self._PATTERN.match(username or ""))


class EmailValidator:
    """Validates email addresses against the domain rules."""

    _PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")

    def is_valid(self, email: str) -> bool:
        """Return True when the email satisfies the rules."""
        return bool(self._PATTERN.match(email or ""))


class PasswordValidator:
    """Validates password strength against the domain rules."""

    def is_valid(self, password: str) -> bool:
        """Return True when the password satisfies the rules."""
        if not password or len(password) < 8:
            return False
        has_digit = any(ch.isdigit() for ch in password)
        has_alpha = any(ch.isalpha() for ch in password)
        return has_digit and has_alpha