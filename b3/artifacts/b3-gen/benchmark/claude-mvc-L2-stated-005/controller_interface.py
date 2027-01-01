from abc import ABC, abstractmethod


class AuthControllerInterface(ABC):
    """Abstract interface exposing controller operations to the view layer.

    Views that need to check session state must depend on this interface
    instead of importing the concrete controller module directly.
    """

    @abstractmethod
    def register(self, username, password):
        """Register a new user and return a result dict."""
        raise NotImplementedError

    @abstractmethod
    def login(self, username, password):
        """Authenticate a user and return a result dict."""
        raise NotImplementedError

    @abstractmethod
    def is_authenticated(self, session_token):
        """Return True if the given session token is valid."""
        raise NotImplementedError