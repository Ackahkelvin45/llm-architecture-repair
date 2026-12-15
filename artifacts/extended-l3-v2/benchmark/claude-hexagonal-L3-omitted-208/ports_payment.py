"""Port describing the payment processing behaviour required by the core."""

from abc import ABC, abstractmethod


class PaymentPort(ABC):
    """Port for charging a customer for the total amount of an order."""

    @abstractmethod
    def charge(self, customer_id: str, amount: float) -> bool:
        """Attempt to charge the given customer the given amount, returning
        True on success and False on decline."""