"""Controller layer: a small runnable entry point simulating incoming
requests (e.g. from an HTTP layer) that drives the registration feature.
"""

from controller_registration import RegistrationController
from view_response import RegistrationView


class RegistrationApiController:
    """Simulates a thin API/CLI front-controller dispatching to
    RegistrationController and printing results via the view layer.
    """

    def __init__(self):
        self.view = RegistrationView()
        self.registration_controller = RegistrationController(view=self.view)

    def run_demo(self):
        """Execute a scripted sequence of requests to demonstrate the flow."""
        requests = [
            ("alice", "alice@example.com", "s3cur3pass"),
            ("bob", "bob@example.com", "hunter22"),
            ("alice", "alice2@example.com", "anotherpass"),  # duplicate username
            ("carol", "not-an-email", "validpass1"),  # invalid email
            ("dan", "dan@example.com", "short"),  # invalid password
        ]

        for username, email, password in requests:
            response = self.registration_controller.handle_register(username, email, password)
            self.view.print_response(response)

        listing_response = self.registration_controller.handle_list_users()
        self.view.print_response(listing_response)


if __name__ == "__main__":
    RegistrationApiController().run_demo()