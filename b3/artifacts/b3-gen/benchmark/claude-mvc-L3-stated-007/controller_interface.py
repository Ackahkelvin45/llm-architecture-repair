from abc import ABC, abstractmethod


class SessionChecker(ABC):
    """
    Abstract contract exposed by the controller layer. Views depend on
    this interface instead of the concrete controller implementation,
    so that session/authentication checks stay decoupled from controller
    internals.
    """

    @abstractmethod
    def is_authenticated(self, token):
        raise NotImplementedError

    @abstractmethod
    def handle_register(self, username, password):
        raise NotImplementedError

    @abstractmethod
    def handle_login(self, username, password):
        raise NotImplementedError