"""Validation classes responsible for checking input data before it reaches services."""

from model_exceptions import ValidationError


class RegistrationValidator:
    """Validates user registration input data."""

    def validate(self, username, email):
        errors = []
        if not username or len(username) < 3:
            errors.append("username must be at least 3 characters")
        if not email or "@" not in email:
            errors.append("email must be valid")
        if errors:
            raise ValidationError("; ".join(errors))


class OrderValidator:
    """Validates order placement input data."""

    def validate(self, items_payload):
        if not items_payload:
            raise ValidationError("order must contain at least one item")
        for entry in items_payload:
            if entry.get("quantity", 0) <= 0:
                raise ValidationError("quantity must be positive")