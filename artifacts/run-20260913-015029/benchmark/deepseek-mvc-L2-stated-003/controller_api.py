"""Controller layer: HTTP-ish request routing for the auth feature."""

from __future__ import annotations

from controller_auth import AuthController
from view_cli import ConsoleView
from view_cli import SessionChecker


class ApiRouter:
    """Routes request-like dicts to controller handlers and a view."""

    def __init__(self, controller: AuthController, view: ConsoleView) -> None:
        self._controller = controller
        self._view = view

    def dispatch(self, action: str, payload: dict) -> str:
        """Dispatch an action to the proper controller handler."""
        if action == "register":
            response = self._controller.handle_register(
                payload.get("username", ""), payload.get("password", "")
            )
            return self._view.render_register(response)
        if action == "login":
            response = self._controller.handle_login(
                payload.get("username", ""), payload.get("password", "")
            )
            return self._view.render_login(response)
        if action == "logout":
            response = self._controller.handle_logout(payload.get("token", ""))
            return self._view.render_logout(response)
        if action == "whoami":
            response = self._controller.handle_whoami(payload.get("token", ""))
            return self._view.render_whoami(response)
        if action == "session":
            return self._view.render_authenticated_state(payload.get("token", ""))
        return f"Unknown action: {action}"