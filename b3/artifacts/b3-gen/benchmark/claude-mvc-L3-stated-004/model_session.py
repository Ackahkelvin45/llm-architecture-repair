"""Domain model for user sessions."""

import uuid


class Session:
    """Represents an authenticated session.

    properties: session_id
    properties: username
    """

    def __init__(self, session_id, username):
        self.session_id = session_id
        self.username = username


class SessionStore:
    """In-memory storage for active sessions."""

    def __init__(self):
        self._sessions = {}

    def create(self, username):
        session_id = str(uuid.uuid4())
        session = Session(session_id, username)
        self._sessions[session_id] = session
        return session

    def get(self, session_id):
        return self._sessions.get(session_id)

    def invalidate(self, session_id):
        self._sessions.pop(session_id, None)