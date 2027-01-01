"""Infrastructure layer: concrete external email delivery adapter."""

from domain_entity import EmailGatewayInterface, User


class SmtpEmailGateway(EmailGatewayInterface):
    """Simulated SMTP-based implementation of the email gateway contract.

    In a real system this class would talk to an external SMTP server or
    third-party email API. Here it simply prints the action to emulate
    that external integration boundary defined by EmailGatewayInterface.
    """

    def __init__(self, smtp_host: str = "smtp.example.com"):
        self._smtp_host = smtp_host

    def send_welcome_email(self, user: User) -> None:
        print(
            f"[SmtpEmailGateway via {self._smtp_host}] "
            f"Sending welcome email to {user.email} for user {user.username}"
        )