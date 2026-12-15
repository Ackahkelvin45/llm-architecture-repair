"""Validation classes that enforce input invariants before hitting the service layer."""

from model_exceptions import ValidationError


class UserRegistrationValidator:
    """Validates raw input data for user registration."""

    def validate(self, username, email, balance):
        """Raise ValidationError if input data is malformed."""
        if not username or not isinstance(username, str):
            raise ValidationError("username must be a non-empty string")
        if not email or "@" not in email:
            raise ValidationError("email must be a valid address")
        if balance is not None and balance < 0:
            raise ValidationError("balance cannot be negative")


class OrderRequestValidator:
    """Validates raw input data for placing an order."""

    def validate(self, user_id, item_specs):
        """Raise ValidationError if the order request is malformed."""
        if not isinstance(user_id, int) or user_id <= 0:
            raise ValidationError("user_id must be a positive integer")
        if not item_specs or not isinstance(item_specs, list):
            raise ValidationError("item_specs must be a non-empty list")
        for spec in item_specs:
            if "product_id" not in spec or "quantity" not in spec:
                raise ValidationError("each item spec needs product_id and quantity")
            if spec["quantity"] <= 0:
                raise ValidationError("quantity must be positive")