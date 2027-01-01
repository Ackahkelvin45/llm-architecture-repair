class UserView:
    """Formats model data into response payloads suitable for clients."""

    def render_success(self, user):
        return {
            "status": "success",
            "data": user.to_dict(),
        }

    def render_error(self, message):
        return {
            "status": "error",
            "message": message,
        }

    def render_user_list(self, users):
        return {
            "status": "success",
            "data": [user.to_dict() for user in users],
        }