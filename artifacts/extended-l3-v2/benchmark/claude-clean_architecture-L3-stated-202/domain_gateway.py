"""Domain-level port describing integration with an external payment processor."""

from abc import ABC, abstractmethod

from domain_value_objects import Money


class PaymentGatewayInterface(ABC):
    """Abstract gateway used to charge customers through an external processor.

    properties: external
    """

    @abstractmethod
    def charge(self, customer_id: str, amount: Money) -> str:
        """Charge the given amount to the customer, returning a transaction reference."""
        raise NotImplementedError