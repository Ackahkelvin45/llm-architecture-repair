from abc import ABC, abstractmethod


class PaymentGatewayPort(ABC):
    """Abstract gateway used to charge customers through an external payment provider.

    properties: external
    """

    @abstractmethod
    def charge(self, customer_id, amount):
        raise NotImplementedError