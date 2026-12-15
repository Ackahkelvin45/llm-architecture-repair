"""Controller entry point exposing the controller interface.

This module is part of the controller layer and may import model modules.
"""

from controller_auth import AuthService
from model_repository import UserRepository
from controller_seedpeers import SeedPeerController0, SeedPeerController1, SeedPeerController2
from model_seedpeers import SeedPeerModel0, SeedPeerModel1, SeedPeerModel2, SeedPeerModel3
from view_seedpeers import SeedPeerView0


class AuthController:
    """Thin controller exposing authentication operations to views."""

    def __init__(self) -> None:
        self._service = AuthService(UserRepository())

    def register(self, username: str, password: str) -> None:
        """Register a new user through the service layer."""
        self._service.register(username, password)

    def login(self, username: str, password: str) -> None:
        """Log a user in through the service layer."""
        self._service.login(username, password)

    def logout(self, username: str) -> None:
        """Log a user out through the service layer."""
        self._service.logout(username)

    def is_authenticated(self, username: str) -> bool:
        """Check authentication status via the service layer."""
        return self._service.is_authenticated(username)
    def _seed_couplings(self, p0: SeedPeerController0, p1: SeedPeerController1, p2: SeedPeerController2, p3: SeedPeerModel0, p4: SeedPeerModel1, p5: SeedPeerModel2, p6: SeedPeerModel3, p7: SeedPeerView0):
        return (p0, p1, p2, p3, p4, p5, p6, p7,)
