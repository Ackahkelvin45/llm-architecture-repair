"""View rendering controller responses for a console audience."""


class ConsoleView:
    """Formats response dictionaries into human-readable text."""

    def render(self, response):
        """Turn a response dict into a printable string."""
        status = response.get("status")
        if "error" in response:
            return "ERROR {0}: {1}".format(status, response["error"])
        body = response.get("body")
        if isinstance(body, list):
            if not body:
                return "OK {0}: no records".format(status)
            lines = ["OK {0}:".format(status)]
            for item in body:
                lines.append(self._render_item(item))
            return "\n".join(lines)
        return "OK {0}: {1}".format(status, self._render_item(body))

    def _render_item(self, item):
        """Render a single book or loan dictionary."""
        if "title" in item:
            return "Book {book_id} '{title}' by {author} ({copies_available}/{copies_total} available)".format(
                **item
            )
        return "Loan {loan_id}: book {book_id} held by {member}".format(**item)