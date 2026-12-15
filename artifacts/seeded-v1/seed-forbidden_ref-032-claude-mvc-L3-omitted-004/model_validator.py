import re


class ValidationError(Exception):
    """Raised when user-supplied registration data fails domain validation rules."""
    pass


class UserValidator:
    """Encapsulates domain validation rules for user registration data (Model concern)."""

    USERNAME_PATTERN = re.compile(r'^[A-Za-z0-9_]{3,20}$')
    EMAIL_PATTERN = re.compile(r'^[^@\s]+@[^@\s]+\.[^@\s]+$')

    def validate_username(self, username):
        if not username or not self.USERNAME_PATTERN.match(username):
            raise ValidationError(
                "Username must be 3-20 characters, alphanumeric or underscore."
            )

    def validate_email(self, email):
        if not email or not self.EMAIL_PATTERN.match(email):
            raise ValidationError("Invalid email address format.")

    def validate_password(self, password):
        if not password or len(password) < 6:
            raise ValidationError("Password must be at least 6 characters long.")

    def validate_registration(self, username, email, password):
        """Run all validation rules required for a new registration."""
        self.validate_username(username)
        self.validate_email(email)
        self.validate_password(password)