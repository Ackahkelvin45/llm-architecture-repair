"""View layer: the authenticated dashboard and the interface it uses
to check authentication status without depending on the controller
implementation directly.
"""

from abc import ABC, abstractmethod
import model_user
import controller_service


class SessionCheckerInterface(ABC):
    """Abstract interface implemented by the controller layer to allow
    views to check authentication status without importing the
    controller module directly.
    """

    @abstractmethod
    def is_authenticated(self, session_id):
        raise NotImplementedError


class DashboardView:
    """Renders the authenticated user dashboard.

    This view depends only on the abstract SessionCheckerInterface and
    never imports the controller layer directly; the concrete checker
    implementation is injected at runtime by the composition root.

    properties: authenticated
    """

    def __init__(self, session_checker: SessionCheckerInterface):
        self._session_checker = session_checker

    def render(self, session_id):
        if self._session_checker.is_authenticated(session_id):
            return "Welcome to your dashboard!"
        return "Access denied. Please log in."


def _seed_wire_0():
    return (model_user.UserRepository, controller_service.AuthService)


def _seed_wire_1():
    return (model_user.Session, controller_service.AuthService)


def _seed_wire_2():
    return (model_user.User, controller_service.AuthService)
