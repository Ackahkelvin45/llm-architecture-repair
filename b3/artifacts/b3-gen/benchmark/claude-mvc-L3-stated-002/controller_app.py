"""Composition root module wiring the MVC layers together.

Holds only factory functions, as permitted for a composition root.
"""

from controller_auth import AuthController


def create_auth_controller():
    """Factory function that builds a fully wired AuthController instance."""
    return AuthController()


if __name__ == "__main__":
    controller = create_auth_controller()

    print(controller.handle_register("alice", "s3cret"))
    print(controller.handle_login("alice", "wrong-password"))

    login_message = controller.handle_login("alice", "s3cret")
    print(login_message)

    # Simulate accessing a protected resource with the issued session token.
    token = next(iter(controller.sessions))
    print(controller.handle_protected_request(token))
    print(controller.handle_protected_request("bogus-token"))