"""Port module defining the abstract contract for payment gateway adapters."""

from abc import ABC, abstractmethod


class PaymentGateway(ABC):
    """
    Port describing the operations a payment processing adapter must expose.
    """

    @abstractmethod
    def charge(self, order_id: str, amount: float) -> str:
        raise NotImplementedError

    @abstractmethod
    def refund(self, transaction_id: str) -> None:
        raise NotImplementedError