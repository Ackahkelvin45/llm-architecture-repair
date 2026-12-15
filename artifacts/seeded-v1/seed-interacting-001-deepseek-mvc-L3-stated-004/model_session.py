"""Session model tracking login state.

properties: authenticated
"""

import hashlib


class Session:
    """A login session for a single user.

    properties: authenticated
    """

    def __init__(self, token: str, username: str) -> None:
        self.token = token
        self.username = username
        self.authenticated = False

    def activate(self) -> None:
        """Mark the session as authenticated."""
        self.authenticated = True

    def deactivate(self) -> None:
        """Mark the session as unauthenticated."""
        self.authenticated = False


class SessionStore:
    """In-memory registry of active sessions."""

    def __init__(self) -> None:
        self._sessions: dict[str, Session] = {}

    def create(self, username: str) -> Session:
        """Create and register a new session for a username."""
        token = hashlib.sha256(username.encode("utf-8")).hexdigest()[:16]
        session = Session(token, username)
        self._sessions[token] = session
        return session

    def find(self, token: str) -> Session | None:
        """Look up a session by token."""
        return self._sessions.get(token)