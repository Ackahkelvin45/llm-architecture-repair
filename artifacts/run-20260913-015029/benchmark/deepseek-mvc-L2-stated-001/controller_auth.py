"""Controller layer: coordinates authentication use cases.

The controller depends on the model layer and is consumed by the view
through a narrow, view-friendly interface.
"""

import hashlib

from model_session import Session, SessionFactory
from model_store import InMemoryUserStore
from model_user import User


class AuthenticationService:
    """Business logic for registration and login.

    properties: authenticated
    """

    def __init__(self, store: InMemoryUserStore, sessions: SessionFactory) -> None:
        self._store = store
        self._sessions = sessions
        self._current: Session = None

    @property
    def authenticated(self) -> bool:
        """Whether a valid session is currently held."""
        return self._current is not None and self._current.authenticated

    def register(self, email: str, password: str) -> User:
        """Create and persist a new user account."""
        if not email or "@" not in email:
            raise ValueError("A valid email address is required")
        if len(password) < 8:
            raise ValueError("Password must be at least 8 characters")
        if self._store.exists(email):
            raise ValueError("An account with that email already exists")

        user = User(
            user_id=str(self._store.count() + 1),
            email=email,
            password_hash=self._hash(password),
        )
        self._store.save(user)
        return user

    def login(self, email: str, password: str) -> Session:
        """Authenticate credentials and open a session."""
        user = self._store.find_by_email(email)
        if user is None or not user.verify_password(self._hash(password)):
            raise ValueError("Invalid credentials")

        user.mark_authenticated()
        self._current = self._sessions.create(user.user_id)
        return self._current

    def logout(self) -> None:
        """Close the active session."""
        if self._current is not None:
            self._current.expire()
        self._current = None

    def current_user_id(self):
        """Return the authenticated user id, or None."""
        if self.authenticated:
            return self._current.user_id
        return None

    def _hash(self, password: str) -> str:
        """Derive a storage hash from a plaintext password."""
        return hashlib.sha256(password.encode("utf-8")).hexdigest()