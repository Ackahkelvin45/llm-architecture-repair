"""Port layer: abstract interface for outbound notifications.

Another "driven" (secondary) port. The core service uses this abstraction to
notify users without knowing the concrete delivery mechanism (email, SMS...).
"""

from abc import ABC, abstractmethod


class NotifierPort(ABC):
    """Abstract port describing how notifications are sent to users.

    Concrete adapters (email, SMS, push, etc.) implement this contract.
    """

    @abstractmethod
    def notify_registration(self, email: str, username: str) -> None:
        """Notify a user that their registration succeeded."""
        raise NotImplementedError