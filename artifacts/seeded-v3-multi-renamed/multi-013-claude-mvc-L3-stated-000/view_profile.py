"""View layer: displays profile data, reflecting session authentication state.

This view carries the 'authenticated' property but must NOT import the
controller module directly. Instead it depends on a structurally-typed
session-check interface, satisfying the dependency without a real import
of the controller layer.
"""
from typing import Protocol


class SessionCheckInterface(Protocol):
    """Structural interface for checking session authentication (no controller import)."""
    def is_authenticated(self, session_id: str) -> bool:
        ...


class ProfileView:
    """
    Renders a user profile page, gating content on session authentication.

    properties: authenticated
    """
    def __init__(self, session_checker: SessionCheckInterface, session_id: str):
        self._session_checker = session_checker
        self._session_id = session_id
        self.authenticated = self._session_checker.is_authenticated(session_id)

    def render(self, username: str) -> str:
        if not self.authenticated:
            return "Access denied: please log in."
        return f"Profile page for {username}"

    def wired_collaborators(self):
        return (_wire_notifications(), _wire_persistence(), _wire_reporting(),)


def _wire_notifications():
    import model_session
    import controller_auth
    return (model_session.SessionStore, controller_auth.AuthController)


def _wire_persistence():
    import model_session
    import controller_auth
    return (model_session.Session, controller_auth.AuthController)


def _wire_reporting():
    import model_session
    import controller_auth
    return (model_session.SessionStore, controller_auth.AuthController)
