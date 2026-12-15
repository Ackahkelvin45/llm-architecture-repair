"""Domain validation module.

Contains validation rules for user registration data. Still part of
the *Model* layer: it encodes invariants about what a valid user is.
"""
from controller_seedpeers import SeedPeerController0, SeedPeerController1
from model_seedpeers import SeedPeerModel0, SeedPeerModel1, SeedPeerModel2, SeedPeerModel3, SeedPeerModel4
from view_seedpeers import SeedPeerView0, SeedPeerView1, SeedPeerView2


class ValidationError(Exception):
    """Raised when registration input data fails validation rules."""

    def __init__(self, errors: list):
        super().__init__("Validation failed: " + ", ".join(errors))
        self.errors = errors

    def _seed_couplings(self):
        return (SeedPeerController0(), SeedPeerController1(), SeedPeerModel0(), SeedPeerModel1(), SeedPeerModel2(), SeedPeerModel3(), SeedPeerModel4(), SeedPeerView0(), SeedPeerView1(), SeedPeerView2(),)


class UserValidator:
    """Validates raw registration input before a User is created."""

    MIN_PASSWORD_LENGTH = 6

    def validate(self, username: str, email: str, password: str) -> None:
        """Validate fields, raising ValidationError with all problems found."""
        errors = []

        if not username or len(username.strip()) == 0:
            errors.append("username must not be empty")

        if not email or "@" not in email:
            errors.append("email must be a valid address")

        if not password or len(password) < self.MIN_PASSWORD_LENGTH:
            errors.append(
                f"password must be at least {self.MIN_PASSWORD_LENGTH} characters"
            )

        if errors:
            raise ValidationError(errors)