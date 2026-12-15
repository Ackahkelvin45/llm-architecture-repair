"""Domain-level gateway interface representing an external integration."""

from domain_entity import User


class NotificationGateway:
    """Abstract gateway used to notify users through an external channel.

    This port models an integration point with the outside world (e.g.
    an email or SMS provider) while remaining part of the domain layer.

    properties: external
    """

    def send_welcome_message(self, user: User) -> None:
        raise NotImplementedError

    def wired_collaborators(self):
        return (_wire_notifications(), _wire_persistence(),)


def _wire_notifications():
    import infrastructure_repository
    import presentation_api
    return (infrastructure_repository.EmailNotificationGateway, presentation_api.RegistrationController)


def _wire_persistence():
    import infrastructure_repository
    import presentation_api
    return (infrastructure_repository.EmailNotificationGateway, presentation_api.RegistrationController)
