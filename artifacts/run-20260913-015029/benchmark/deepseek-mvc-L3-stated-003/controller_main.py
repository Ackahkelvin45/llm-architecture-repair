"""Entry point demonstrating registration, login and logout flows."""

from controller_wiring import build_application


class ApplicationRunner:
    """Drives a scripted scenario through the wired view."""

    def __init__(self, view):
        """Store the view used to execute the scenario."""
        self._view = view

    def run(self) -> None:
        """Execute the demo scenario and print each rendered result."""
        print(self._view.render_session())
        print(self._view.render_register("ada", "secret123"))
        print(self._view.render_login("ada", "wrong"))
        print(self._view.render_login("ada", "secret123"))
        print(self._view.render_session())
        print(self._view.render_logout())
        print(self._view.render_session())


if __name__ == "__main__":
    ApplicationRunner(build_application()).run()