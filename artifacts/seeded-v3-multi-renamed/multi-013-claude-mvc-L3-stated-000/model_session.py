"""Model layer: Session entity and store used to track authenticated sessions."""
import uuid


class Session:
    """
    Represents an authenticated session bound to a username.

    properties: session_id, username
    """
    def __init__(self, username: str):
        self.session_id = str(uuid.uuid4())
        self.username = username


class SessionStore:
    """
    In-memory store of active Session objects.

    properties: sessions
    """
    def __init__(self):
        self._sessions = {}

    def create(self, username: str) -> Session:
        session = Session(username)
        self._sessions[session.session_id] = session
        return session

    def get(self, session_id: str):
        return self._sessions.get(session_id)

    def is_valid(self, session_id: str) -> bool:
        return session_id in self._sessions

    def destroy(self, session_id: str) -> None:
        self._sessions.pop(session_id, None)