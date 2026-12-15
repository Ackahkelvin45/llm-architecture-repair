from abc import ABC, abstractmethod


class PaymentGatewayPort(ABC):
    """Port describing the payment capability required by the core."""

    @abstractmethod
    def charge(self, customer_id, amount):
        raise NotImplementedError