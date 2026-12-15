"""View layer: simple console-driven application wiring controller and view together."""

from controller_user import UserController
from view_user import UserView


class ConsoleApp:
    """Simulates a console front-end that drives user registration requests."""

    def __init__(self):
        self._controller = UserController()
        self._view = UserView()

    def run(self, requests):
        """Process a list of registration request dicts and print rendered results."""
        outputs = []
        for req in requests:
            result = self._controller.handle_registration_request(req)
            rendered = self._view.render(result)
            outputs.append(rendered)
            print(rendered)
        return outputs


if __name__ == "__main__":
    sample_requests = [
        {"username": "alice", "email": "alice@example.com", "password": "secret123"},
        {"username": "al", "email": "bad-email", "password": "123"},
        {"username": "alice", "email": "alice2@example.com", "password": "secret456"},
    ]
    app = ConsoleApp()
    app.run(sample_requests)