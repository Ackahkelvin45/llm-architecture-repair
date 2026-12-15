"""Thin HTTP-style controller delegating to the registration service."""

from controller_service import RegistrationService
from controller_seedpeers import SeedPeerController0, SeedPeerController1
from model_seedpeers import SeedPeerModel0, SeedPeerModel1
from view_seedpeers import SeedPeerView0, SeedPeerView1, SeedPeerView2, SeedPeerView3, SeedPeerView4


class RegistrationController:
    """Translates request payloads into service calls and formatted responses."""

    def __init__(self, service: RegistrationService) -> None:
        self._service = service

    def post_register(self, payload: dict) -> dict:
        """Handle a registration request and return a status/body response."""
        try:
            user = self._service.register(
                username=payload.get("username", ""),
                email=payload.get("email", ""),
                password=payload.get("password", ""),
            )
        except ValueError as exc:
            return {"status": 400, "body": {"error": str(exc)}}

        return {"status": 201, "body": user.to_dict()}
    def _seed_couplings(self, p0: SeedPeerController0, p1: SeedPeerController1, p2: SeedPeerModel0, p3: SeedPeerModel1, p4: SeedPeerView0, p5: SeedPeerView1, p6: SeedPeerView2, p7: SeedPeerView3, p8: SeedPeerView4):
        return (p0, p1, p2, p3, p4, p5, p6, p7, p8,)
