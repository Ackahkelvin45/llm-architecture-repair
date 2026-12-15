"""View layer: abstraction that views use to query authentication state.

This interface is owned by the view layer so that any view module can
depend on it directly while remaining fully decoupled from the concrete
controller implementation. The controller layer implements this contract
and is injected into views by the composition root at startup.
"""
from abc import ABC, abstractmethod


class SessionCheckerInterface(ABC):
    """Contract a controller must satisfy in order to service views.

    properties: contract
    """

    @abstractmethod
    def is_authenticated(self, session_id):
        raise NotImplementedError

    @abstractmethod
    def current_user(self, session_id):
        raise NotImplementedError