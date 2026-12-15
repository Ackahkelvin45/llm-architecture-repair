"""Validation rules for user registration data."""


class ValidationError(Exception):
    """Raised when registration data fails validation."""
    pass


class UserValidator:
    """Validates username, email, and password fields for registration."""

    def validate_username(self, username):
        if not username or len(username) < 3:
            raise ValidationError("Username must be at least 3 characters long.")

    def validate_email(self, email):
        if not email or "@" not in email or "." not in email.split("@")[-1]:
            raise ValidationError("Invalid email address.")

    def validate_password(self, password):
        if not password or len(password) < 6:
            raise ValidationError("Password must be at least 6 characters long.")

    def validate(self, username, email, password):
        self.validate_username(username)
        self.validate_email(email)
        self.validate_password(password)