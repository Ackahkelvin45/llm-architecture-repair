"""Presentation layer for the authentication feature.

properties: authenticated
"""

from __future__ import annotations

from typing import Protocol


class SessionChecker(Protocol):
    """Narrow interface the view relies on for session checks."""

    def check_session(self, token: str) -> bool:
        """Return True when the token maps to an authenticated session."""
        ...


class ConsoleView:
    """Renders auth results for a terminal client.

    properties: authenticated
    """

    def __init__(self, session_checker: SessionChecker) -> None:
        self._session_checker = session_checker

    def render_register(self, response: dict) -> str:
        """Format a registration response."""
        if response.get("ok"):
            return f"Registered user: {response['username']}"
        return f"Registration failed: {response.get('error')}"

    def render_login(self, response: dict) -> str:
        """Format a login response."""
        if response.get("ok"):
            return f"Logged in. Token: {response['token']}"
        return f"Login failed: {response.get('error')}"

    def render_logout(self, response: dict) -> str:
        """Format a logout response."""
        return "Logged out." if response.get("ok") else "No active session."

    def render_whoami(self, response: dict) -> str:
        """Format an identity response."""
        if response.get("ok"):
            return f"Current user: {response['username']}"
        return "Not authenticated."

    def render_authenticated_state(self, token: str) -> str:
        """Render session state using only the controller interface."""
        if self._session_checker.check_session(token):
            return "Session is authenticated."
        return "Session is not authenticated."