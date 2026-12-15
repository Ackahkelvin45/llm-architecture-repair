"""Payment gateway port interface (driven port)."""

from abc import ABC, abstractmethod


class PaymentGatewayPort(ABC):
    """Abstract interface for charging customers through a payment provider."""

    @abstractmethod
    def charge(self, customer_id: str, amount: float) -> bool:
        """Attempt to charge the given amount, returning success as bool."""
        raise NotImplementedError