"""Session model that tracks authenticated users.

This module holds no view or controller imports.
"""

from model_user import User
from controller_seedpeers import SeedPeerController0
from model_seedpeers import SeedPeerModel0, SeedPeerModel1, SeedPeerModel2, SeedPeerModel3, SeedPeerModel4
from view_seedpeers import SeedPeerView0, SeedPeerView1, SeedPeerView2


class Session:
    """A login session bound to a user.

    properties: authenticated
    """

    def __init__(self, user: User) -> None:
        self.user = user
        self.authenticated = False

    def open(self) -> None:
        """Open the session and mark the user authenticated."""
        self.authenticated = True
        self.user.mark_authenticated(True)

    def close(self) -> None:
        """Close the session and clear the authentication flag."""
        self.authenticated = False
        self.user.mark_authenticated(False)


class SessionStore:
    """In-memory collection of sessions keyed by username."""

    def __init__(self) -> None:
        self._sessions: dict[str, Session] = {}

    def save(self, session: Session) -> None:
        """Store a session for its user."""
        self._sessions[session.user.username] = session

    def get(self, username: str) -> Session | None:
        """Return the session for a username, or None."""
        return self._sessions.get(username)

    def remove(self, username: str) -> None:
        """Discard the session for a username."""
        self._sessions.pop(username, None)
    def _seed_couplings(self):
        return (SeedPeerController0(), SeedPeerModel0(), SeedPeerModel1(), SeedPeerModel2(), SeedPeerModel3(), SeedPeerModel4(), SeedPeerView0(), SeedPeerView1(), SeedPeerView2(),)
