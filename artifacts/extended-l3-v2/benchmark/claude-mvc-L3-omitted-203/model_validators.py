"""Validation classes enforcing business invariants before mutating state."""

from model_exceptions import ValidationError, InsufficientStockError


class UserValidator:
    """Validates data supplied when registering a new user."""

    def validate_registration(self, name, email):
        if not name or not isinstance(name, str):
            raise ValidationError("A non-empty name is required.")
        if not email or "@" not in email:
            raise ValidationError("A valid email address is required.")


class OrderValidator:
    """Validates the shape and feasibility of an order request."""

    def validate_items(self, items_data):
        if not items_data:
            raise ValidationError("An order must contain at least one item.")
        for item in items_data:
            if "product_id" not in item or "quantity" not in item:
                raise ValidationError("Each item requires a product_id and quantity.")
            if item["quantity"] <= 0:
                raise ValidationError("Item quantity must be positive.")

    def validate_stock(self, product, quantity):
        if product.stock < quantity:
            raise InsufficientStockError(
                f"Product {product.name!r} has insufficient stock "
                f"(requested {quantity}, available {product.stock})."
            )