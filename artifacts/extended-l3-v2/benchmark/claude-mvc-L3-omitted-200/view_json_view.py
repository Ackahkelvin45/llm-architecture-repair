"""View responsible for rendering response payloads as JSON strings."""

import json


class JSONView:
    """Formats a response dictionary into a JSON-encoded string."""

    def render(self, payload):
        return json.dumps(payload, default=str)