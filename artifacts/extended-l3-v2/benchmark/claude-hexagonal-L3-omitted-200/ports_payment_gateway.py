"""Port describing payment processing capabilities."""
from abc import ABC, abstractmethod
from core_domain import Money, Customer


class PaymentResult:
    """Represents the outcome of a payment charge attempt."""

    def __init__(self, success: bool, transaction_id: str = None, reason: str = None):
        self.success = success
        self.transaction_id = transaction_id
        self.reason = reason


class PaymentGateway(ABC):
    """Abstract port used to charge customers for their orders."""

    @abstractmethod
    def charge(self, customer: Customer, amount: Money) -> PaymentResult:
        """Attempt to charge the customer the given amount."""