from abc import ABC, abstractmethod


class SessionAuthInterface(ABC):
    """
    Abstract interface exposed by the controller layer for session
    and authentication related queries.

    Views that need to know whether a session is authenticated must
    depend on this interface rather than on the concrete controller
    implementation, keeping the presentation layer decoupled from
    controller internals.
    """

    @abstractmethod
    def is_authenticated(self, session_token):
        raise NotImplementedError

    @abstractmethod
    def login(self, username, password):
        raise NotImplementedError

    @abstractmethod
    def register(self, username, password):
        raise NotImplementedError