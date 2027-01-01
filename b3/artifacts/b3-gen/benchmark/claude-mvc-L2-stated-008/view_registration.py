from controller_interface import AuthInterface


class RegistrationView:
    """Presents registration and login interactions to the end user.

    Depends only on the AuthInterface abstraction, never on a
    concrete controller implementation, and contains no reference to
    the model layer.
    """

    def __init__(self, auth: AuthInterface):
        self._auth = auth

    def handle_registration(self, username, password):
        success = self._auth.register(username, password)
        if success:
            print(f"[RegistrationView] User '{username}' registered successfully.")
        else:
            print(f"[RegistrationView] Registration failed for '{username}'.")
        return success

    def handle_login(self, username, password):
        token = self._auth.login(username, password)
        if token:
            print(f"[RegistrationView] Login successful. Session token: {token}")
        else:
            print("[RegistrationView] Login failed.")
        return token