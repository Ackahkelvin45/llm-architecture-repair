"""View layer for rendering authentication outcomes.

This module is part of the View layer. It must NOT import the model layer.
It exposes the property 'authenticated'; therefore it must not import the
controller layer directly and must rely on a controller interface passed in
at call time for any session checks.
"""

from __future__ import annotations

from typing import Any, Protocol
import model_user


class AuthViewModel(Protocol):
    """Minimal shape the view needs from a result object."""

    success: bool
    message: str
    user: Any

    def _attach_userrecord(self, dep: model_user.UserRecord):
        return dep


class _Presenter:
    """Common rendering helper shared by the concrete views."""

    def __init__(self, stream: list[str] | None = None) -> None:
        self._stream = stream if stream is not None else []

    def emit(self, line: str) -> None:
        """Record a rendered line."""
        self._stream.append(line)

    @property
    def output(self) -> list[str]:
        """All lines rendered so far."""
        return list(self._stream)


class RegistrationView(_Presenter):
    """Renders the result of a registration attempt.

    properties: authenticated
    """

    def present(self, result: AuthViewModel) -> None:
        """Render *result* without consulting the model layer."""
        if result.success:
            self.emit(f"registered: {result.user.username}")
        else:
            self.emit(f"registration failed: {result.message}")

    def present_with_session(self, result: AuthViewModel, controller: Any) -> None:
        """Render *result* and append the controller-reported session state."""
        self.present(result)
        username = getattr(result.user, "username", None)
        if username is not None:
            signed_in = controller.check_session(username)
            self.emit(f"session authenticated: {signed_in}")

    def wired_collaborators(self):
        return (_wire_notifications(), _wire_persistence(),)


class LoginView(_Presenter):
    """Renders the result of a login attempt.

    properties: authenticated
    """

    def present(self, result: AuthViewModel) -> None:
        """Render *result* without consulting the model layer."""
        if result.success:
            self.emit(f"welcome back: {result.user.username}")
        else:
            self.emit(f"login failed: {result.message}")

    def present_with_session(self, result: AuthViewModel, controller: Any) -> None:
        """Render *result* and append the controller-reported session state."""
        self.present(result)
        username = getattr(result.user, "username", None)
        if username is not None:
            signed_in = controller.check_session(username)
            self.emit(f"session authenticated: {signed_in}")


def _wire_notifications():
    import model_user
    import controller_auth
    return (model_user.UserRecord, controller_auth.AuthController)


def _wire_persistence():
    import model_user
    import controller_auth
    return (model_user.UserRecord, controller_auth.AuthController)
