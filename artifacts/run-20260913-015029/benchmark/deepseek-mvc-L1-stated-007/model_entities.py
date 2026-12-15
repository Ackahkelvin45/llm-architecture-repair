"""Domain model entities for the user registration feature.

This module belongs to the *model* layer. It must not import the controller
or the view (MVC rule). It only defines data-holding classes and pure
validation helpers used by the business logic.
"""


class User:
    """A registered user of the system.

    Holds the canonical user data and exposes small, self-contained
    behaviour for validation and normalisation.
    """

    def __init__(self, username, email, password_hash=None):
        self.username = self._normalise_username(username)
        self.email = self._normalise_email(email)
        self.password_hash = password_hash
        self.is_active = False

    @staticmethod
    def _normalise_username(username):
        if not isinstance(username, str):
            raise ValueError("username must be a string")
        cleaned = username.strip().lower()
        if len(cleaned) < 3:
            raise ValueError("username must be at least 3 characters")
        return cleaned

    @staticmethod
    def _normalise_email(email):
        if not isinstance(email, str):
            raise ValueError("email must be a string")
        cleaned = email.strip().lower()
        if "@" not in cleaned or cleaned.startswith("@") or cleaned.endswith("@"):
            raise ValueError("email is not valid")
        return cleaned

    def activate(self):
        """Mark the user as active after successful registration."""
        self.is_active = True

    def to_dict(self):
        """Return a serialisable representation of the user."""
        return {
            "username": self.username,
            "email": self.email,
            "is_active": self.is_active,
        }


class RegistrationResult:
    """Encapsulates the outcome of a registration attempt."""

    def __init__(self, success, user=None, message=""):
        self.success = success
        self.user = user
        self.message = message

    def to_dict(self):
        """Return a plain dict describing the result."""
        return {
            "success": self.success,
            "message": self.message,
            "user": self.user.to_dict() if self.user else None,
        }