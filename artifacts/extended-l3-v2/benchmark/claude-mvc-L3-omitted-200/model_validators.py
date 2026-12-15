"""Validation classes enforcing invariants before mutating the model."""


class UserRegistrationValidator:
    """Validates data supplied when registering a new user."""

    def validate(self, username, email):
        errors = []
        if not username or not username.strip():
            errors.append("username must not be empty")
        if not email or "@" not in email:
            errors.append("email must be a valid address")
        if errors:
            raise ValueError("; ".join(errors))
        return True


class OrderPlacementValidator:
    """Validates that requested order items can be fulfilled against stock."""

    def validate(self, requested_items, product_repository):
        errors = []
        if not requested_items:
            errors.append("order must contain at least one item")
        for product_id, quantity in requested_items:
            if quantity <= 0:
                errors.append(f"quantity for product {product_id} must be positive")
                continue
            product = product_repository.get(product_id)
            if product is None:
                errors.append(f"product {product_id} does not exist")
            elif not product.has_sufficient_stock(quantity):
                errors.append(f"insufficient stock for product {product_id}")
        if errors:
            raise ValueError("; ".join(errors))
        return True