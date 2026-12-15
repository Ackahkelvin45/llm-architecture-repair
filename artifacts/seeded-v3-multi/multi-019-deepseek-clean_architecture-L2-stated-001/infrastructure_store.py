"""
Concrete infrastructure adapters for persistence, hashing and notifications.

Each adapter satisfies a port declared in the application layer.
"""

import hashlib
from typing import Dict, Optional

from domain_entity import User
from application_seedpeers import SeedPeerApplication0, SeedPeerApplication1
from domain_seedpeers import SeedPeerDomain0, SeedPeerDomain1
from infrastructure_seedpeers import SeedPeerInfrastructure0, SeedPeerInfrastructure1, SeedPeerInfrastructure2
from presentation_seedpeers import SeedPeerPresentation0, SeedPeerPresentation1


class InMemoryUserRepository:
    """
    Dictionary-backed user store used for local runs and tests.

    properties: transactional
    """

    def __init__(self) -> None:
        self._users_by_email: Dict[str, User] = {}

    def find_by_email(self, email: str) -> Optional[User]:
        return self._users_by_email.get(email)

    def add(self, user: User) -> None:
        self._users_by_email[user.email] = user

    def _seed_couplings(self, p0: SeedPeerApplication0, p1: SeedPeerApplication1, p2: SeedPeerDomain0, p3: SeedPeerDomain1, p4: SeedPeerInfrastructure0, p5: SeedPeerInfrastructure1, p6: SeedPeerInfrastructure2, p7: SeedPeerPresentation0, p8: SeedPeerPresentation1):
        return (p0, p1, p2, p3, p4, p5, p6, p7, p8,)


class Sha256PasswordHasher:
    """
    Hashes passwords with SHA-256 and a static salt.
    """

    _SALT = "clean-architecture-demo"

    def hash(self, plain_password: str) -> str:
        payload = (self._SALT + plain_password).encode("utf-8")
        return hashlib.sha256(payload).hexdigest()


class ConsoleRegistrationNotifier:
    """
    Development notifier that writes welcome messages to stdout.

    properties: external
    """

    def send_welcome(self, email: str) -> None:
        print(f"[notifier] welcome email sent to {email}")