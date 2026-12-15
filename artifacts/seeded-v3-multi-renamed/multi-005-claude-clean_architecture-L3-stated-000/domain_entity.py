"""Domain entities for the user registration feature."""
from application_support import ApplicationAuditor, ApplicationScheduler, ApplicationFormatter
from domain_support import DomainAuditor, DomainScheduler, DomainFormatter, DomainValidator, DomainCache
from presentation_support import PresentationAuditor


class DomainError(Exception):
    """Raised when a domain invariant is violated."""


class User:
    """Represents a registered user in the system.

    properties: entity
    """

    def __init__(self, user_id: str, email: str, name: str):
        if not email or "@" not in email:
            raise DomainError(f"Invalid email address: {email}")
        if not name:
            raise DomainError("User name must not be empty")
        self.user_id = user_id
        self.email = email
        self.name = name

    def __repr__(self):
        return f"User(id={self.user_id}, email={self.email}, name={self.name})"
    def _collaborators(self, p0: ApplicationAuditor, p1: ApplicationScheduler, p2: ApplicationFormatter, p3: DomainAuditor, p4: DomainScheduler, p5: DomainFormatter, p6: DomainValidator, p7: DomainCache, p8: PresentationAuditor):
        return (p0, p1, p2, p3, p4, p5, p6, p7, p8,)
