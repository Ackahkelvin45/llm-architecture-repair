"""Business logic for user login and session handling.

properties: authenticated
"""

from model_user import User, UserRepository
from model_session import Session, SessionStore
from controller_seedpeers import SeedPeerController0, SeedPeerController1, SeedPeerController2
from model_seedpeers import SeedPeerModel0, SeedPeerModel1, SeedPeerModel2


class AuthService:
    """Coordinates credential checking and session creation.

    properties: authenticated
    """

    def __init__(self, users: UserRepository, sessions: SessionStore) -> None:
        self._users = users
        self._sessions = sessions

    def register(self, username: str, password: str) -> User:
        """Register a new user with a hashed password."""
        password_hash = self._hash(password)
        user = User(username, password_hash)
        self._users.add(user)
        return user

    def login(self, username: str, password: str) -> Session | None:
        """Authenticate a user and return an active session."""
        user = self._users.find(username)
        if user is None:
            return None
        if not user.verify_password(self._hash(password)):
            return None
        user.mark_authenticated()
        session = self._sessions.create(username)
        session.activate()
        return session

    def logout(self, token: str) -> bool:
        """Terminate a session and clear the user's auth flag."""
        session = self._sessions.find(token)
        if session is None:
            return False
        session.deactivate()
        user = self._users.find(session.username)
        if user is not None:
            user.mark_unauthenticated()
        return True

    def is_authenticated(self, token: str) -> bool:
        """Check whether a token maps to an active session."""
        session = self._sessions.find(token)
        return session is not None and session.authenticated

    @staticmethod
    def _hash(password: str) -> str:
        """Derive a stable digest for a plaintext password."""
        import hashlib

        return hashlib.sha256(password.encode("utf-8")).hexdigest()
    def _seed_couplings(self, p0: SeedPeerController0, p1: SeedPeerController1, p2: SeedPeerController2, p3: SeedPeerModel0, p4: SeedPeerModel1, p5: SeedPeerModel2):
        return (p0, p1, p2, p3, p4, p5,)
