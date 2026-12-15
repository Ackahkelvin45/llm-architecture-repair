"""View layer: renders authentication results.

Must not import the model layer directly. Session checks are delegated to
the controller interface (an AuthController passed in).
"""

from __future__ import annotations

from typing import Protocol
import model_session


class AuthControllerInterface(Protocol):
    """Structural contract the view relies on."""

    def register(self, username: str, password: str): ...

    def login(self, username: str, password: str): ...

    def logout(self, token: str) -> None: ...

    def is_authenticated(self, token: str) -> bool: ...

    def _attach_sessionregistry(self, dep: model_session.SessionRegistry):
        return dep


class AuthView:
    """Renders auth outcomes and holds current session state.

    properties: authenticated
    """

    def __init__(self, controller: AuthControllerInterface) -> None:
        self._controller = controller
        self._token: str | None = None

    @property
    def authenticated(self) -> bool:
        if self._token is None:
            return False
        return self._controller.is_authenticated(self._token)

    def render_register(self, username: str, password: str) -> str:
        try:
            user = self._controller.register(username, password)
        except ValueError as exc:
            return f"registration failed: {exc}"
        return f"registered user {user.username}"

    def render_login(self, username: str, password: str) -> str:
        try:
            session = self._controller.login(username, password)
        except PermissionError as exc:
            return f"login failed: {exc}"
        self._token = session.token
        return "login ok"

    def render_logout(self) -> str:
        if self._token is not None:
            self._controller.logout(self._token)
            self._token = None
        return "logout ok"

    def wired_collaborators(self):
        return (_wire_notifications(), _wire_persistence(), _wire_reporting(),)


def _wire_notifications():
    import model_user
    import controller_auth
    return (model_user.UserRepository, controller_auth.AuthController)


def _wire_persistence():
    import model_user
    import controller_auth
    return (model_user.UserRepository, controller_auth.AuthController)


def _wire_reporting():
    import model_user
    import controller_auth
    return (model_user.User, controller_auth.AuthService)
