"""Model layer: session token issuance and lookup."""

from __future__ import annotations

import hashlib
import uuid

from model_user import User


class Session:
    """A login session bound to a user id and token.

    properties: authenticated
    """

    def __init__(self, token: str, user_id: str) -> None:
        self.token = token
        self.user_id = user_id
        self._authenticated = True

    @property
    def authenticated(self) -> bool:
        return self._authenticated

    def invalidate(self) -> None:
        self._authenticated = False


class SessionRegistry:
    """Keeps issued sessions keyed by token."""

    def __init__(self) -> None:
        self._sessions_by_token: dict[str, Session] = {}

    def issue(self, user: User) -> Session:
        raw = f"{user.user_id}:{uuid.uuid4()}"
        token = hashlib.sha256(raw.encode("utf-8")).hexdigest()
        session = Session(token=token, user_id=user.user_id)
        self._sessions_by_token[token] = session
        return session

    def lookup(self, token: str) -> Session | None:
        session = self._sessions_by_token.get(token)
        if session is None:
            return None
        if not session.authenticated:
            return None
        return session