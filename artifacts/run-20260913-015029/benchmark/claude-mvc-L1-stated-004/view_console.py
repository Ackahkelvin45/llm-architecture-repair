"""Presentation layer for the registration feature.

This module MUST NOT import the model layer. It only deals with
plain primitive data (strings, dicts) passed in by the controller.
"""


class RegistrationView:
    """Handles all user-facing output for the registration feature.

    Knows nothing about domain entities or business logic; it only
    renders plain data structures handed to it by the controller.
    """

    def display_success(self, user_data: dict) -> None:
        """Print a success message given a plain dict representation of a user."""
        print("=== Registration Successful ===")
        print(f"Username: {user_data.get('username')}")
        print(f"Email:    {user_data.get('email')}")

    def display_error(self, message: str) -> None:
        """Print an error message to the user."""
        print("=== Registration Failed ===")
        print(f"Error: {message}")

    def display_user_list(self, usernames) -> None:
        """Print the current list of registered usernames."""
        print("=== Registered Users ===")
        for name in usernames:
            print(f"- {name}")


class ConsolePrompt:
    """Simple helper for collecting registration input in a console app."""

    def collect_registration_input(self) -> dict:
        """Prompt the user (via stdin) for registration fields.

        Returns a plain dict with keys: username, email, password.
        """
        username = input("Enter username: ")
        email = input("Enter email: ")
        password = input("Enter password: ")
        return {"username": username, "email": email, "password": password}