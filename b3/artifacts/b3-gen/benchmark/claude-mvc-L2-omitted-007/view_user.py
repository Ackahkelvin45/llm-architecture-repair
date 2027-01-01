"""View layer: formats data returned by the controller into response payloads."""


class UserView:
    """Renders User domain objects and messages into JSON-serializable dicts."""

    def render_user(self, user):
        return {
            "status": "success",
            "data": {
                "id": user.user_id,
                "username": user.username,
                "email": user.email,
            },
        }

    def render_user_list(self, users):
        return {
            "status": "success",
            "data": [
                {"id": u.user_id, "username": u.username, "email": u.email}
                for u in users
            ],
        }

    def render_error(self, message):
        return {"status": "error", "message": message}