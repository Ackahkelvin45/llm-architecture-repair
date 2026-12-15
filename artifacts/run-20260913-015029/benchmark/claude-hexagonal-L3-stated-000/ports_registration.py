"""Ports module.

Defines the abstract input and output ports for the user registration
feature. These are pure interfaces with no dependency on the core or
adapters layers.
"""

from abc import ABC, abstractmethod


class RegistrationPort(ABC):
    """Driving (input) port describing the registration use case.

    properties: port
    """

    @abstractmethod
    def register_user(self, name: str, email: str):
        """Register a new user and return a result/confirmation."""
        raise NotImplementedError


class NotificationPort(ABC):
    """Driven (output) port describing notification capability.

    properties: port
    """

    @abstractmethod
    def notify(self, email: str, message: str) -> None:
        """Send a notification message to the given email."""
        raise NotImplementedError