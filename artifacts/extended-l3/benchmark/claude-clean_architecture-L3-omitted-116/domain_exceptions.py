class DomainError(Exception):
    """Base class for domain-level errors."""
    pass


class InsufficientStockError(DomainError):
    """Raised when a product does not have enough stock to satisfy an order."""

    def __init__(self, product_id):
        super().__init__(f"Insufficient stock for product {product_id}")
        self.product_id = product_id


class ProductNotFoundError(DomainError):
    """Raised when a referenced product cannot be found."""

    def __init__(self, product_id):
        super().__init__(f"Product {product_id} not found")
        self.product_id = product_id


class CustomerNotFoundError(DomainError):
    """Raised when a referenced customer cannot be found."""

    def __init__(self, customer_id):
        super().__init__(f"Customer {customer_id} not found")
        self.customer_id = customer_id


class InvalidOrderError(DomainError):
    """Raised when an order fails a domain validation rule."""
    pass