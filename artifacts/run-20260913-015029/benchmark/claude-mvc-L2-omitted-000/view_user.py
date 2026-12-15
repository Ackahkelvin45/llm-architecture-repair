"""View layer: formats controller results into human-readable output."""


class UserView:
    """Formats registration results for presentation to the end user."""

    @staticmethod
    def render(result):
        """Render a result dict returned by the controller into a display string."""
        if result["success"]:
            data = result["data"]
            return (
                f"Registration successful! Welcome, {data['username']} "
                f"(id={data['user_id']}, email={data['email']})."
            )
        else:
            errors = result["data"].get("errors", ["Unknown error."])
            return "Registration failed:\n" + "\n".join(f"- {e}" for e in errors)