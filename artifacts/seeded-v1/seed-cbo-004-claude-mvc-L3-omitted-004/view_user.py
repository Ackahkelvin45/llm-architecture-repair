from controller_seedpeers import SeedPeerController0
from model_seedpeers import SeedPeerModel0, SeedPeerModel1, SeedPeerModel2, SeedPeerModel3, SeedPeerModel4
from view_seedpeers import SeedPeerView0, SeedPeerView1, SeedPeerView2, SeedPeerView3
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
    def _seed_couplings(self):
        return (SeedPeerController0(), SeedPeerModel0(), SeedPeerModel1(), SeedPeerModel2(), SeedPeerModel3(), SeedPeerModel4(), SeedPeerView0(), SeedPeerView1(), SeedPeerView2(), SeedPeerView3(),)
