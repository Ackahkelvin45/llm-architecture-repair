from domain_interfaces import NotificationGateway


class EmailNotificationGateway(NotificationGateway):
    """Concrete adapter that sends a welcome email via an external service.

    properties: external
    """

    def __init__(self):
        self._sent_messages = []

    def send_welcome_message(self, user):
        message = f"Welcome {user.username}, please check your inbox at {user.email}!"
        self._sent_messages.append(message)
        return message

    def sent_messages(self):
        return list(self._sent_messages)