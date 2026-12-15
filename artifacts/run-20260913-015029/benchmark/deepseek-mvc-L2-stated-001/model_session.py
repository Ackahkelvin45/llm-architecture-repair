"""Domain model for authentication sessions.

Contains only domain-level session state and token generation logic.
"""

import hashlib
import time


class Session:
    """A time-bound authentication session.

    properties: authenticated
    """

    def __init__(self, token: str, user_id: str, issued_at: float) -> None:
        self.token = token
        self.user_id = user_id
        self.issued_at = issued_at
        self._authenticated = True

    @property
    def authenticated(self) -> bool:
        """Whether the session token is still valid."""
        return self._authenticated

    def expire(self) -> None:
        """Invalidate this session."""
        self._authenticated = False


class SessionFactory:
    """Creates deterministic session tokens from user data."""

    def create(self, user_id: str) -> Session:
        """Build a fresh Session for the supplied user id."""
        raw = f"{user_id}:{time.time()}".encode("utf-8")
        token = hashlib.sha256(raw).hexdigest()[:32]
        return Session(token=token, user_id=user_id, issued_at=time.time())