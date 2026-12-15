"""Model-layer service that implements user registration business rules.

This module is part of the Model layer. It must not import the controller
layer or the view layer.
"""

from __future__ import annotations

import hashlib
import hmac
import os
from dataclasses import dataclass

from model_user import UserRecord, UserRepository
from controller_seedpeers import SeedPeerController0, SeedPeerController1
from model_seedpeers import SeedPeerModel0, SeedPeerModel1, SeedPeerModel2, SeedPeerModel3, SeedPeerModel4
from view_seedpeers import SeedPeerView0, SeedPeerView1


@dataclass
class RegistrationResult:
    """Outcome of a registration attempt."""

    success: bool
    message: str
    user: UserRecord | None = None

    def _seed_couplings(self, p0: SeedPeerController0, p1: SeedPeerController1, p2: SeedPeerModel0, p3: SeedPeerModel1, p4: SeedPeerModel2, p5: SeedPeerModel3, p6: SeedPeerModel4, p7: SeedPeerView0, p8: SeedPeerView1):
        return (p0, p1, p2, p3, p4, p5, p6, p7, p8,)


class RegistrationService:
    """Business logic for registering and authenticating users."""

    _SALT = b"python-mvc-demo-salt"

    def __init__(self, repository: UserRepository) -> None:
        self._repository = repository

    def _hash(self, password: str) -> str:
        """Derive a deterministic password hash."""
        return hmac.new(self._SALT, password.encode("utf-8"), hashlib.sha256).hexdigest()

    def register(self, username: str, password: str) -> RegistrationResult:
        """Register a new user account.

        Validates the username and password, stores the record and returns a
        structured result describing the outcome.
        """
        username = username.strip()
        if not username:
            return RegistrationResult(False, "username must not be empty")
        if len(password) < 8:
            return RegistrationResult(False, "password must be at least 8 characters")
        if self._repository.find(username) is not None:
            return RegistrationResult(False, "username already taken")

        record = self._repository.add(username, self._hash(password))
        return RegistrationResult(True, "registration successful", record)

    def authenticate(self, username: str, password: str) -> RegistrationResult:
        """Authenticate a user and mark the session record as authenticated."""
        record = self._repository.find(username)
        if record is None:
            return RegistrationResult(False, "unknown user")
        if record.password_hash != self._hash(password):
            return RegistrationResult(False, "invalid password")

        record.authenticated = True
        return RegistrationResult(True, "authentication successful", record)