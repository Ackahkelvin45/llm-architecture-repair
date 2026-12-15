import re

from model_exceptions import ValidationError


class UserRegistrationValidator:
    """Validates raw input supplied when registering a new user."""

    _EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")

    def validate(self, username, email, password):
        if not username or len(username) < 3:
            raise ValidationError("Username must be at least 3 characters long")
        if not email or not self._EMAIL_RE.match(email):
            raise ValidationError("Email address is invalid")
        if not password or len(password) < 6:
            raise ValidationError("Password must be at least 6 characters long")


class OrderValidator:
    """Validates raw input supplied when placing an order."""

    def validate(self, user_id, items):
        if user_id is None:
            raise ValidationError("user_id is required")
        if not items:
            raise ValidationError("Order must contain at least one item")
        for entry in items:
            if "product_id" not in entry or "quantity" not in entry:
                raise ValidationError("Each item requires product_id and quantity")
            if entry["quantity"] <= 0:
                raise ValidationError("Quantity must be a positive integer")