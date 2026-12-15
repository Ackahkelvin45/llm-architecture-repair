"""
Controller layer: application entry point demonstrating the MVC flow
for the user registration feature.
"""

from controller_registration import RegistrationController
from view_response import RegistrationView


def run_demo():
    """Run a small demonstration of the registration flow end-to-end."""
    controller = RegistrationController()
    view = RegistrationView()

    requests = [
        {"username": "alice", "email": "alice@example.com", "password": "supersecret"},
        {"username": "al", "email": "bad-email", "password": "short"},
        {"username": "alice", "email": "alice2@example.com", "password": "anotherpass1"},
    ]

    for req in requests:
        response = controller.handle_register_request(req)
        print(view.render_console(response))
        print("-" * 40)

    login_response = controller.handle_login_request(
        {"username": "alice", "password": "supersecret"}
    )
    print(view.render_console(login_response))


if __name__ == "__main__":
    run_demo()