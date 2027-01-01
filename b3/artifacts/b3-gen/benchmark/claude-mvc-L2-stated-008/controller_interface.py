from abc import ABC, abstractmethod


class AuthInterface(ABC):
    """Abstract interface describing authentication operations.

    Views depend on this interface rather than on any concrete
    controller implementation, keeping the view layer decoupled from
    controller internals. Session checks are performed exclusively
    through this interface.
    """

    @abstractmethod
    def register(self, username, password):
        """Register a new user. Returns True on success."""
        raise NotImplementedError

    @abstractmethod
    def login(self, username, password):
        """Authenticate a user and return a session token or None."""
        raise NotImplementedError

    @abstractmethod
    def is_authenticated(self, token):
        """Return True if the given session token is valid."""
        raise NotImplementedError