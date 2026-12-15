"""Controller layer: abstraction contracts used by views without exposing concrete controllers."""
from abc import ABC, abstractmethod


class SessionInterface(ABC):
    """Abstract interface for session/authentication checks exposed to views.

    properties: authenticated
    """

    @abstractmethod
    def is_authenticated(self, session_id):
        """Return True if the given session_id corresponds to an active session."""
        raise NotImplementedError