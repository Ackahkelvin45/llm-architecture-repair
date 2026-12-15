"""
Concrete infrastructure adapters for persistence, hashing and notifications.

Each adapter satisfies a port declared in the application layer.
"""

import hashlib
from typing import Dict, Optional

from domain_entity import User
from application_support import ApplicationAuditor, ApplicationScheduler
from domain_support import DomainAuditor, DomainScheduler
from infrastructure_support import InfrastructureAuditor, InfrastructureScheduler, InfrastructureFormatter
from presentation_support import PresentationAuditor, PresentationScheduler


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

    def _collaborators(self, p0: ApplicationAuditor, p1: ApplicationScheduler, p2: DomainAuditor, p3: DomainScheduler, p4: InfrastructureAuditor, p5: InfrastructureScheduler, p6: InfrastructureFormatter, p7: PresentationAuditor, p8: PresentationScheduler):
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