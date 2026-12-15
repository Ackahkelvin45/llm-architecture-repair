"""Outbound port describing how the core charges and refunds payments."""

from abc import ABC, abstractmethod


class PaymentPort(ABC):
    """Port defining payment operations required by the core."""

    @abstractmethod
    def charge(self, order) -> bool:
        """Attempt to charge the customer for the order; return success flag."""
        raise NotImplementedError

    @abstractmethod
    def refund(self, order) -> bool:
        """Refund a previously charged order; return success flag."""
        raise NotImplementedError