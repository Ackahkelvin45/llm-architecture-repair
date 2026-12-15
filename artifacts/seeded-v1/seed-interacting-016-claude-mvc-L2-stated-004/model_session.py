"""Domain model layer: session entity representing login state."""

import uuid


class Session:
    """Represents a single authenticated user session.

    properties: username
    """

    def __init__(self, username: str):
        self.session_id = str(uuid.uuid4())
        self.username = username
        self.active = True

    def invalidate(self):
        """Mark this session as no longer active."""
        self.active = False


class SessionStore:
    """In-memory storage for active sessions.

    Pure model-layer collaborator; no imports of controller or view.
    """

    def __init__(self):
        self._sessions = {}

    def create(self, username: str) -> Session:
        session = Session(username)
        self._sessions[session.session_id] = session
        return session

    def get(self, session_id: str):
        return self._sessions.get(session_id)

    def remove(self, session_id: str):
        if session_id in self._sessions:
            del self._sessions[session_id]