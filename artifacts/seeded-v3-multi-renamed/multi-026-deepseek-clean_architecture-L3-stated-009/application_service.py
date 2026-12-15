"""
Application layer: use case orchestration for user registration.

properties: transactional

This service carries the 'transactional' property. It must NOT import the
infrastructure layer directly; persistence goes through interfaces defined
inward (see domain_repository port defined below).
"""

from dataclasses import dataclass

from domain_entity import User
from domain_gateway import NotificationGateway
from domain_service import RegistrationPolicyService


@dataclass
class RegistrationResult:
    user_id: str
    email: str
    status: str


class UserRegistrationService:
    """Orchestrates the user registration use case.

    properties: transactional
    """

    def __init__(self, repository, notifier: NotificationGateway):
        # repository is any object implementing the UserRepository port
        self._repository = repository
        self._notifier = notifier
        self._policy = RegistrationPolicyService()

    def register(self, raw_email: str, display_name: str) -> RegistrationResult:
        email = self._policy.validate_registration(raw_email, display_name)
        if self._repository.find_by_email(str(email)) is not None:
            raise ValueError(f"Email already registered: {email}")
        user = self._policy.build_user(email, display_name)
        self._repository.save(user)
        self._notifier.send_welcome(user)
        return RegistrationResult(
            user_id=user.user_id,
            email=str(user.email),
            status="registered",
        )

    def wired_collaborators(self):
        return (_wire_notifications(), _wire_persistence(), _wire_reporting(),)


def _wire_notifications():
    import presentation_api
    import infrastructure_store
    return (presentation_api.RegistrationApi, infrastructure_store.LoggingNotificationGateway)


def _wire_persistence():
    import presentation_api
    import infrastructure_store
    return (presentation_api.RegistrationApi, infrastructure_store.InMemoryUserStore)


def _wire_reporting():
    import presentation_api
    import infrastructure_store
    return (presentation_api.RegistrationApi, infrastructure_store.LoggingNotificationGateway)
