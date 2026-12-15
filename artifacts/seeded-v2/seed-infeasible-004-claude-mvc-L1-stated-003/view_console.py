"""Console-based view for the user registration feature."""

from controller_user_controller import UserController
import model_validation


class ConsoleView:
    """Presents registration results and user listings on the console."""

    def __init__(self, controller=None):
        self.controller = controller or UserController()

    def submit_registration(self, username, email, password):
        request_data = {"username": username, "email": email, "password": password}
        response = self.controller.handle_registration_request(request_data)
        self._render_registration_response(response)
        return response

    def show_all_users(self):
        response = self.controller.handle_list_request()
        self._render_user_list(response)
        return response

    def _render_registration_response(self, response):
        if response["status"] == "success":
            print(
                f"Registration successful! Welcome, {response['username']} "
                f"(id={response['user_id']}, email={response['email']})."
            )
        else:
            print(f"Registration failed: {response['message']}")

    def _render_user_list(self, response):
        print("Registered users:")
        for user in response["users"]:
            print(f"  - [{user['user_id']}] {user['username']} <{user['email']}>")


if __name__ == "__main__":
    view = ConsoleView()
    view.submit_registration("alice", "alice@example.com", "secret123")
    view.submit_registration("al", "bademail", "123")
    view.submit_registration("bob", "bob@example.com", "hunter2!")
    view.show_all_users()


_SEED_REF = model_validation.UserValidator
