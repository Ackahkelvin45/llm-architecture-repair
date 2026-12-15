"""Infrastructure layer adapter that talks to an external notification
provider on behalf of the domain's NotificationGateway interface."""

from domain_entity import User, NotificationGateway


class EmailNotificationGateway(NotificationGateway):
    """
    Concrete adapter that simulates sending an email through an external
    email service provider.
    """

    def notify_registration(self, user: User) -> None:
        # Simulated call to an external email provider's API.
        print(f"[external-email-service] Sending welcome email to {user.email}")