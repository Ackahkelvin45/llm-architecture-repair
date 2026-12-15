from view_response import BaseView, ViewResponse


class UserView(BaseView):
    """Formats User domain objects into response envelopes for callers."""

    def render_registration_success(self, user):
        data = {"user_id": user.user_id, "username": user.username, "email": user.email}
        return ViewResponse(True, data=data).to_dict()

    def render_user(self, user):
        data = {"user_id": user.user_id, "username": user.username, "email": user.email}
        return ViewResponse(True, data=data).to_dict()