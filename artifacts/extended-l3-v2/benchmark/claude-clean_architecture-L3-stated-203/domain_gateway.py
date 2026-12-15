"""Domain-level interface describing an external payment integration."""

import abc

from domain_value_objects import Money


class PaymentGatewayInterface(abc.ABC):
    """Abstract gateway contract for charging customers through an external payment processor.

    properties: external
    """

    @abc.abstractmethod
    def charge(self, customer_id: str, amount: Money) -> bool:
        raise NotImplementedError