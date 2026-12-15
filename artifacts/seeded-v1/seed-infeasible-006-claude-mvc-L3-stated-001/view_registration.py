class RegistrationView:
    """
    Presents a simple registration and login interface to the user.
    Communicates with the controller layer only through an object
    injected by the composition root, so no direct import of the
    controller module is required here.
    """
    def __init__(self, auth_controller):
        self._auth_controller = auth_controller

    def render_registration_form(self):
        return "Please provide a username and password to register."

    def submit_registration(self, username, password):
        result = self._auth_controller.register(username, password)
        if result["status"] == "ok":
            return f"Registration successful for user id {result['user_id']}."
        return f"Registration failed: {result.get('message', 'unknown error')}"

    def submit_login(self, username, password):
        result = self._auth_controller.login(username, password)
        if result["status"] == "ok":
            return result["token"]
        return None