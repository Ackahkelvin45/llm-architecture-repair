"""Infrastructure layer: notification adapter implementing the gateway port."""

from domain_gateway import NotificationGatewayPort


class ConsoleNotificationGateway(NotificationGatewayPort):
    """Adapter that writes welcome messages to standard output.

    properties: external
    """

    def send_welcome(self, email_value: str, display_name: str) -> None:
        """Emit a welcome notice for the displayed recipient."""
        print(f"[email] To: {email_value} | Welcome, {display_name}!")