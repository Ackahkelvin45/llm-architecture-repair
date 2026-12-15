"""Infrastructure layer: concrete adapters implementing domain ports."""

from typing import Dict, Optional

from domain_entity import User
from domain_repository import UserRepositoryInterface, EmailGatewayInterface
from application_support import ApplicationAuditor, ApplicationScheduler, ApplicationFormatter
from domain_support import DomainAuditor, DomainScheduler, DomainFormatter
from infrastructure_support import InfrastructureAuditor
from presentation_support import PresentationAuditor, PresentationScheduler


class InMemoryUserRepository(UserRepositoryInterface):
    """Concrete in-memory implementation of the user repository port.

    properties: persistence_adapter
    """

    def __init__(self) -> None:
        self._storage: Dict[str, User] = {}

    def find_by_email(self, email: str) -> Optional[User]:
        for user in self._storage.values():
            if user.email == email:
                return user
        return None

    def save(self, user: User) -> None:
        self._storage[user.user_id] = user


class ConsoleEmailGateway(EmailGatewayInterface):
    """Concrete adapter that simulates sending email through an external
    provider by printing to the console.

    properties: external
    """

    def send_welcome_email(self, user: User) -> None:
        print(f"[ConsoleEmailGateway] Sending welcome email to {user.email}")
    def _collaborators(self, p0: ApplicationAuditor, p1: ApplicationScheduler, p2: ApplicationFormatter, p3: DomainAuditor, p4: DomainScheduler, p5: DomainFormatter, p6: InfrastructureAuditor, p7: PresentationAuditor, p8: PresentationScheduler):
        return (p0, p1, p2, p3, p4, p5, p6, p7, p8,)
