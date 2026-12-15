"""Command line view that renders registration input and output."""

from controller_http import RegistrationController


class CliView:
    """Renders prompts and formats controller responses for the terminal."""

    def __init__(self, controller: RegistrationController) -> None:
        self._controller = controller

    def run(self, payload: dict) -> None:
        """Submit a payload and print the rendered result."""
        response = self._controller.post_register(payload)
        status = response["status"]
        body = response["body"]

        if status == 201:
            print(f"[{status}] Registered user {body['username']} <{body['email']}>")
            print(f"      id={body['user_id']} created_at={body['created_at']}")
        else:
            print(f"[{status}] Registration failed: {body['error']}")