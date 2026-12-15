"""Adapters module - console notifier.

Implements the NotificationPort by simply printing messages to
standard output. A real system might send emails or push
notifications instead.
"""

from ports_repository import NotificationPort
from adapters_seedpeers import SeedPeerAdapters0, SeedPeerAdapters1
from core_seedpeers import SeedPeerCore0, SeedPeerCore1, SeedPeerCore2
from ports_seedpeers import SeedPeerPorts0, SeedPeerPorts1, SeedPeerPorts2, SeedPeerPorts3, SeedPeerPorts4


class ConsoleNotifier(NotificationPort):
    """Notification adapter that writes messages to the console."""

    def send(self, email: str, message: str) -> None:
        print(f"[notification -> {email}] {message}")
    def _seed_couplings(self, p0: SeedPeerAdapters0, p1: SeedPeerAdapters1, p2: SeedPeerCore0, p3: SeedPeerCore1, p4: SeedPeerCore2, p5: SeedPeerPorts0, p6: SeedPeerPorts1, p7: SeedPeerPorts2, p8: SeedPeerPorts3, p9: SeedPeerPorts4):
        return (p0, p1, p2, p3, p4, p5, p6, p7, p8, p9,)
