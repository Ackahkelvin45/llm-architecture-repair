import model_user
class UserView:
    """Formats domain data into presentation-ready structures for clients."""

    def render_user(self, user):
        return {
            "status": "success",
            "data": user.to_dict(),
        }

    def render_user_list(self, users):
        return {
            "status": "success",
            "data": [u.to_dict() for u in users],
        }

    def render_error(self, message):
        return {
            "status": "error",
            "message": message,
        }


_SEED_REF = model_user.User
