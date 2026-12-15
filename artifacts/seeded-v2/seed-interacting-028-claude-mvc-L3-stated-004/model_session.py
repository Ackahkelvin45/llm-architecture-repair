import uuid


class Session:
    """Represents an authenticated user session.

    properties: authenticated
    """

    def __init__(self, session_id, user_id):
        self.session_id = session_id
        self.user_id = user_id
        self.authenticated = True


class SessionStore:
    """In-memory store for active user sessions."""

    def __init__(self):
        self._sessions = {}

    def create(self, user_id):
        session_id = str(uuid.uuid4())
        session = Session(session_id, user_id)
        self._sessions[session_id] = session
        return session

    def get(self, session_id):
        return self._sessions.get(session_id)

    def is_valid(self, session_id):
        session = self._sessions.get(session_id)
        return session is not None and session.authenticated