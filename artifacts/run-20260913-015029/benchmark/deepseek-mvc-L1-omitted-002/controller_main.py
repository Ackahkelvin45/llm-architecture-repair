"""Composition root wiring the layers together and exercising the feature."""

from controller_http import ShortLinkController
from model_memory_repository import InMemoryLinkRepository
from model_service import ShortLinkService
from view_cli import CliView


def build_controller() -> ShortLinkController:
    """Construct the object graph and return a ready-to-use controller."""
    repository = InMemoryLinkRepository()
    service = ShortLinkService(repository)
    view = CliView()
    return ShortLinkController(service, view)


def main() -> None:
    """Run a small end-to-end scenario through the controller."""
    controller = build_controller()

    print(controller.register_customer("c-1", "Ada Lovelace", "ada@example.com"))
    print(controller.register_customer("c-2", "Bad Email", "not-an-email"))

    response = controller.create_link("c-1", "https://example.com/very/long/path")
    print(response)
    short_code = response.split()[1]

    print(controller.resolve_link(short_code))
    print(controller.resolve_link("deadbeef"))

    print(controller.deactivate_link("c-2", short_code))
    print(controller.deactivate_link("c-1", short_code))
    print(controller.resolve_link(short_code))


if __name__ == "__main__":
    main()