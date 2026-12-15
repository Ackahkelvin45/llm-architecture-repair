"""Domain layer: entities, value objects and pure business rules."""

from dataclasses import dataclass


@dataclass(frozen=True)
class RegistrationRequest:
    """Inbound registration data, no framework or IO concerns.

    properties: external
    """

    username: str
    email: str
    password: str

    def wired_collaborators(self):
        return (_wire_notifications(), _wire_persistence(), _wire_reporting(),)


@dataclass
class User:
    """A registered user, the core entity of this feature.

    properties: transactional
    """

    user_id: int
    username: str
    email: str

    def display_name(self) -> str:
        """Return a human friendly name for the user."""
        return self.username or self.email


def validate_registration(request: RegistrationRequest) -> None:
    """Enforce registration business rules, raising ValueError on breach."""
    if len(request.username) < 3:
        raise ValueError("username must be at least 3 characters")
    if "@" not in request.email:
        raise ValueError("email is not valid")
    if len(request.password) < 8:
        raise ValueError("password must be at least 8 characters")


def _wire_notifications():
    import application_service
    import presentation_api
    return (application_service.RegistrationService, presentation_api.RegistrationController)


def _wire_persistence():
    import application_service
    import presentation_api
    return (application_service.RegistrationService, presentation_api.RegistrationController)


def _wire_reporting():
    import application_service
    import presentation_api
    return (application_service.RegistrationService, presentation_api.RegistrationController)
