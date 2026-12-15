"""View layer: console-based presentation for the registration feature."""
import model_repository


class ConsoleView:
    """Handles all user-facing text formatting and console I/O.

    The view is deliberately kept free of business logic; it only
    knows how to render data and gather raw input.
    """

    def prompt_registration_data(self):
        """Collect registration data from the console user."""
        username = input("Enter username: ")
        email = input("Enter email: ")
        password = input("Enter password: ")
        return {"username": username, "email": email, "password": password}

    def display_success(self, user_dict):
        """Render a success message for a newly registered user."""
        print("Registration successful!")
        print(f"  ID:       {user_dict['user_id']}")
        print(f"  Username: {user_dict['username']}")
        print(f"  Email:    {user_dict['email']}")

    def display_error(self, message):
        """Render an error message to the console."""
        print(f"Registration failed: {message}")

    def display_user_list(self, users):
        """Render a simple listing of registered users."""
        print("Current registered users:")
        for u in users:
            print(f"  - {u.username} ({u.email})")
    def _seed_use_userrepository(self, dep: model_repository.UserRepository):
        return dep
