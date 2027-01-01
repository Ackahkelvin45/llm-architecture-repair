from application_service import UserRegistrationService
from infrastructure_store import InMemoryUserRepository, EmailNotificationGateway


def build_user_registration_service() -> UserRegistrationService:
    """Factory function composing concrete infrastructure into the service.

    This module acts as the composition root: it is the single place
    where application-level abstractions are bound to infrastructure
    implementations. It holds no classes, only factory functions, so it
    is exempt from the transactional no-infrastructure-import rule.
    """
    repository = InMemoryUserRepository()
    gateway = EmailNotificationGateway()
    return UserRegistrationService(repository=repository, gateway=gateway)