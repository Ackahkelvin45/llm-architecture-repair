"""Domain layer: core entities and validation errors for user registration."""


class ValidationError(Exception):
    """Raised when user input data fails domain validation rules."""

    def __init__(self, message: str):
        super().__init__(message)
        self.message = message


class User:
    """Represents a registered user in the system.

    This is a plain domain entity with no knowledge of persistence,
    controllers, or presentation concerns.
    """

    def __init__(self, user_id: int, username: str, email: str, password_hash: str):
        self.user_id = user_id
        self.username = username
        self.email = email
        self.password_hash = password_hash

    @staticmethod
    def validate(username: str, email: str, password: str) -> None:
        """Validate raw registration fields, raising ValidationError on failure."""
        if not username or len(username) < 3:
            raise ValidationError("Username must be at least 3 characters long.")
        if "@" not in email or "." not in email:
            raise ValidationError("Email address is invalid.")
        if not password or len(password) < 6:
            raise ValidationError("Password must be at least 6 characters long.")

    def to_dict(self) -> dict:
        """Return a serializable representation of the user (no password hash)."""
        return {
            "user_id": self.user_id,
            "username": self.username,
            "email": self.email,
        }