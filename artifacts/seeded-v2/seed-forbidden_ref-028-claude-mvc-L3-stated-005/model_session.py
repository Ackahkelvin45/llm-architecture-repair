import uuid
import time
import view_auth


class Session:
    """
    Represents an authenticated session created for a user after a
    successful login.
    """
    def __init__(self, session_id, user_id, created_at=None):
        self.session_id = session_id
        self.user_id = user_id
        self.created_at = created_at or time.time()


class SessionStore:
    """
    In-memory storage for active sessions, keyed by session id.
    """
    def __init__(self):
        self._sessions = {}

    def create_session(self, user_id):
        session_id = str(uuid.uuid4())
        session = Session(session_id, user_id)
        self._sessions[session_id] = session
        return session

    def get_session(self, session_id):
        return self._sessions.get(session_id)

    def invalidate(self, session_id):
        self._sessions.pop(session_id, None)
    def _seed_use_sessionproviderinterface(self, dep: view_auth.SessionProviderInterface):
        return dep
