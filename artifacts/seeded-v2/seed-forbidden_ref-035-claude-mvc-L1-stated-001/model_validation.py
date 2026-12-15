"""Domain validation rules module.

Contains validation logic that belongs to the model layer. It has no
knowledge of controllers or views.
"""


class ValidationError(Exception):
    """Raised when domain validation rules are violated."""
    pass


class RegistrationValidator:
    """Encapsulates validation rules for user registration data.

    Kept in the model layer because these are domain invariants,
    independent of how requests arrive (controller) or how results
    are displayed (view).
    """

    MIN_USERNAME_LEN = 3
    MIN_PASSWORD_LEN = 6

    def validate_username(self, username: str) -> None:
        if not username or len(username) < self.MIN_USERNAME_LEN:
            raise ValidationError(
                f"Username must be at least {self.MIN_USERNAME_LEN} characters long."
            )
        if not username.isalnum():
            raise ValidationError("Username must be alphanumeric.")

    def validate_password(self, password: str) -> None:
        if not password or len(password) < self.MIN_PASSWORD_LEN:
            raise ValidationError(
                f"Password must be at least {self.MIN_PASSWORD_LEN} characters long."
            )

    def validate_email(self, email: str) -> None:
        if not email or "@" not in email or "." not in email.split("@")[-1]:
            raise ValidationError("Email address is not valid.")

    def validate_all(self, username: str, password: str, email: str) -> None:
        """Run all validation rules, raising on the first failure."""
        self.validate_username(username)
        self.validate_password(password)
        self.validate_email(email)