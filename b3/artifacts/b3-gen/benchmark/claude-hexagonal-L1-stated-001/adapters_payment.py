"""Adapter: fake payment gateway and stock checker implementations."""

from ports_order import PaymentGatewayPort, StockCheckerPort


class SimplePaymentGatewayAdapter(PaymentGatewayPort):
    """A stand-in payment gateway that declines a blacklisted token."""

    def __init__(self, declined_tokens=None):
        self._declined_tokens = declined_tokens or {"DECLINE_ME"}

    def charge(self, amount: float, card_token: str) -> bool:
        if card_token in self._declined_tokens:
            return False
        return amount >= 0


class InMemoryStockCheckerAdapter(StockCheckerPort):
    """A stand-in stock checker backed by an in-process dictionary."""

    def __init__(self, stock: dict = None):
        self._stock = stock or {}

    def has_stock(self, product_id: str, quantity: int) -> bool:
        available = self._stock.get(product_id, 0)
        return available >= quantity

    def set_stock(self, product_id: str, quantity: int) -> None:
        """Helper to configure available stock for a product."""
        self._stock[product_id] = quantity