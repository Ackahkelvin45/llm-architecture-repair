
import uuid


class Session:
    """Represents an authenticated user session.

    properties: authenticated
    """

    def __init__(self, username):
        self.session_id = str(uuid.uuid4())
        self.username = username
        self.authenticated = True


class SessionRepository:
    """In-memory storage/repository for active Session entities."""

    def __init__(self):
        self._sessions = {}

    def add(self, session):
        self._sessions[session.session_id] = session

    def get(self, session_id):
        return self._sessions.get(session_id)

    def remove(self, session_id):
        self._sessions.pop(session_id, None)