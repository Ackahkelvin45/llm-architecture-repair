"""Presentation layer that renders service results to a text interface."""

from model_entities import ShortLink


class CliView:
    """Formats domain results as human-readable strings."""

    def render_link(self, link: ShortLink) -> str:
        """Render a newly created short link."""
        return f"Created {link.short_code} -> {link.original_url}"

    def render_resolution(self, short_code: str, original_url: str) -> str:
        """Render the result of resolving a short code."""
        return f"{short_code} resolves to {original_url}"

    def render_error(self, message: str) -> str:
        """Render a failure message."""
        return f"ERROR: {message}"

    def render_customer(self, customer_id: str, name: str) -> str:
        """Render a newly registered customer."""
        return f"Registered customer {customer_id} ({name})"