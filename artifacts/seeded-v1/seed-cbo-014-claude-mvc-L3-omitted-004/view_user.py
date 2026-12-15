from controller_seedpeers import SeedPeerController0, SeedPeerController1
from model_seedpeers import SeedPeerModel0, SeedPeerModel1, SeedPeerModel2, SeedPeerModel3, SeedPeerModel4
from view_seedpeers import SeedPeerView0, SeedPeerView1, SeedPeerView2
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
    def _seed_couplings(self, p0: SeedPeerController0, p1: SeedPeerController1, p2: SeedPeerModel0, p3: SeedPeerModel1, p4: SeedPeerModel2, p5: SeedPeerModel3, p6: SeedPeerModel4, p7: SeedPeerView0, p8: SeedPeerView1, p9: SeedPeerView2):
        return (p0, p1, p2, p3, p4, p5, p6, p7, p8, p9,)
