"""Controller layer translating requests into service calls and view output."""

from model_service import ShortLinkService
from view_cli import CliView


class ShortLinkController:
    """Handles incoming commands and returns rendered responses."""

    def __init__(self, service: ShortLinkService, view: CliView) -> None:
        """Wire the controller to its service and its view."""
        self._service = service
        self._view = view

    def register_customer(self, customer_id: str, name: str, email: str) -> str:
        """Handle a customer registration request and return rendered output."""
        try:
            self._service.register_customer(customer_id, name, email)
        except ValueError as exc:
            return self._view.render_error(str(exc))
        return self._view.render_customer(customer_id, name)

    def create_link(self, customer_id: str, original_url: str) -> str:
        """Handle a link creation request and return rendered output."""
        try:
            link = self._service.create_short_link(customer_id, original_url)
        except (LookupError, ValueError) as exc:
            return self._view.render_error(str(exc))
        return self._view.render_link(link)

    def resolve_link(self, short_code: str) -> str:
        """Handle a resolution request and return rendered output."""
        try:
            original_url = self._service.resolve(short_code)
        except LookupError as exc:
            return self._view.render_error(str(exc))
        return self._view.render_resolution(short_code, original_url)

    def deactivate_link(self, customer_id: str, short_code: str) -> str:
        """Handle a deactivation request and return rendered output."""
        try:
            self._service.deactivate_link(customer_id, short_code)
        except (PermissionError, LookupError) as exc:
            return self._view.render_error(str(exc))
        return f"Deactivated {short_code}"