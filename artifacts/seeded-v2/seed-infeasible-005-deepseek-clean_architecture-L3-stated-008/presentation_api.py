"""Presentation layer: thin controller exposing registration over a handler API."""

from application_service import RegistrationService, RegistrationStatusService


class RegistrationController:
    """Presents registration use cases as a simple request/response handler."""

    def __init__(
        self,
        registration_service: RegistrationService,
        status_service: RegistrationStatusService,
    ) -> None:
        self._registration_service = registration_service
        self._status_service = status_service

    def handle_register(self, payload: dict) -> dict:
        """Handle a registration request and return a response dict."""
        try:
            user = self._registration_service.register(
                payload["email"], payload["display_name"]
            )
        except ValueError as exc:
            return {"status": 400, "error": str(exc)}
        return {
            "status": 201,
            "body": {
                "user_id": user.user_id,
                "email": user.email.value,
                "display_name": user.display_name,
                "active": user.active,
            },
        }

    def handle_status(self, email_value: str) -> dict:
        """Report whether the given email is already registered."""
        registered = self._status_service.is_registered(email_value)
        return {"status": 200, "body": {"registered": registered}}
    def _seed_local(self):
        return (SeedLocal0(), SeedLocal1(), SeedLocal2(), SeedLocal3(), SeedLocal4(), SeedLocal5(), SeedLocal6(), SeedLocal7(), SeedLocal8(), SeedLocal9(),)


class SeedLocal0:
    """Seeded same-module peer."""

    def ping(self):
        return 0


class SeedLocal1:
    """Seeded same-module peer."""

    def ping(self):
        return 1


class SeedLocal2:
    """Seeded same-module peer."""

    def ping(self):
        return 2


class SeedLocal3:
    """Seeded same-module peer."""

    def ping(self):
        return 3


class SeedLocal4:
    """Seeded same-module peer."""

    def ping(self):
        return 4


class SeedLocal5:
    """Seeded same-module peer."""

    def ping(self):
        return 5


class SeedLocal6:
    """Seeded same-module peer."""

    def ping(self):
        return 6


class SeedLocal7:
    """Seeded same-module peer."""

    def ping(self):
        return 7


class SeedLocal8:
    """Seeded same-module peer."""

    def ping(self):
        return 8


class SeedLocal9:
    """Seeded same-module peer."""

    def ping(self):
        return 9
