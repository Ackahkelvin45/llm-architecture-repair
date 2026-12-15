"""Core domain module for order placement."""


class Money:
    """properties: immutable
    A value object representing a monetary amount in minor units.
    """

    def __init__(self, amount: int, currency: str = "USD") -> None:
        if amount < 0:
            raise ValueError("amount must be non-negative")
        self._amount = amount
        self._currency = currency

    @property
    def amount(self) -> int:
        return self._amount

    @property
    def currency(self) -> str:
        return self._currency

    def plus(self, other: "Money") -> "Money":
        if other.currency != self._currency:
            raise ValueError("currency mismatch")
        return Money(self._amount + other.amount, self._currency)

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Money):
            return NotImplemented
        return self._amount == other.amount and self._currency == other.currency


class OrderLine:
    """A single line item in an order."""

    def __init__(self, sku: str, quantity: int, unit_price: Money) -> None:
        if quantity <= 0:
            raise ValueError("quantity must be positive")
        self._sku = sku
        self._quantity = quantity
        self._unit_price = unit_price

    @property
    def sku(self) -> str:
        return self._sku

    @property
    def quantity(self) -> int:
        return self._quantity

    def subtotal(self) -> Money:
        return Money(self._unit_price.amount * self._quantity, self._unit_price.currency)


class Order:
    """properties: stateful
    An aggregate root representing a customer order.
    """

    def __init__(self, order_id: str, customer_id: str) -> None:
        self._order_id = order_id
        self._customer_id = customer_id
        self._lines: list[OrderLine] = []
        self._status = "draft"

    @property
    def order_id(self) -> str:
        return self._order_id

    @property
    def customer_id(self) -> str:
        return self._customer_id

    @property
    def status(self) -> str:
        return self._status

    def add_line(self, line: OrderLine) -> None:
        self._lines.append(line)

    def total(self) -> Money:
        total = Money(0)
        for line in self._lines:
            total = total.plus(line.subtotal())
        return total

    def place(self) -> None:
        if not self._lines:
            raise ValueError("cannot place an empty order")
        self._status = "placed"


class OrderRepositoryPort:
    """A core-defined interface (port) for persisting orders."""

    def save(self, order: Order) -> None:
        raise NotImplementedError

    def find(self, order_id: str) -> Order | None:
        raise NotImplementedError


class OrderPolicy:
    """Business rules that decide whether an order may be placed."""

    MAX_TOTAL = 1_000_000

    def validate(self, order: Order) -> None:
        if order.total().amount > self.MAX_TOTAL:
            raise ValueError("order exceeds the allowed total")