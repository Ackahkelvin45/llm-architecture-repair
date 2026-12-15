"""Application-level result objects and error types."""

from domain_service import OrderPricingService


class PlaceOrderResult:
    """Encapsulates the outcome of a place-order use case invocation."""

    def __init__(self, success: bool, order=None, error: str = ""):
        self.success = success
        self.order = order
        self.error = error

    def total(self) -> float:
        """Return the priced total when the result is successful."""
        if not self.success or self.order is None:
            return 0.0
        return getattr(self.order, "priced_total", 0.0)


class OrderCommandHandler:
    """Wraps PlaceOrderService to return structured results instead of raising."""

    def __init__(self, service):
        self._service = service

    def handle(self, customer_id: str, sku: str, quantity: int, unit_price: float) -> PlaceOrderResult:
        """Execute the place-order use case and normalise errors."""
        try:
            order = self._service.place(customer_id, sku, quantity, unit_price)
        except (ValueError, LookupError) as exc:
            return PlaceOrderResult(False, error=str(exc))
        return PlaceOrderResult(True, order=order)