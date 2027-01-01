"""Controller layer: abstraction consumed by the view layer.

Defines the contract that concrete controllers must fulfil so that the
view layer can depend on an interface instead of a concrete controller
implementation.
"""

from abc import ABC, abstractmethod


class AuthenticationPort(ABC):
    """Abstract interface for authentication operations used by views.

    properties: none
    """

    @abstractmethod
    def register(self, username, password):
        """Register a new user and return a result dictionary."""
        raise NotImplementedError

    @abstractmethod
    def login(self, username, password):
        """Authenticate a user and return a result dictionary with a token."""
        raise NotImplementedError

    @abstractmethod
    def is_authenticated(self, session_token):
        """Return True if the given session token is currently valid."""
        raise NotImplementedError