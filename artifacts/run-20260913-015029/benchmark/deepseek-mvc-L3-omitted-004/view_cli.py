"""View layer: renders controller responses for the console."""


class UserView:
    """Renders user-related responses produced by UserController."""

    def render_register(self, status, body):
        """Render the result of a registration request."""
        if status == 201:
            user = body["user"]
            return f"Registered {user['username']} (id={user['user_id']})"
        return f"Registration failed [{status}]: {body.get('error', 'unknown error')}"

    def render_get_user(self, status, body):
        """Render the result of a single user lookup."""
        if status == 200:
            user = body["user"]
            return f"User {user['user_id']}: {user['username']} <{user['email']}>"
        return f"Lookup failed [{status}]: {body.get('error', 'unknown error')}"