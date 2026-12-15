"""Presentation layer that renders order data as HTTP-style responses."""

import json


class OrderView:
    """Formats order results and errors into serialisable responses."""

    def render_order(self, order, status_code=201):
        """Render a single order as a JSON response dictionary."""
        return {
            "status_code": status_code,
            "content_type": "application/json",
            "body": json.dumps(order.to_dict()),
        }

    def render_orders(self, orders, status_code=200):
        """Render a collection of orders as a JSON response dictionary."""
        return {
            "status_code": status_code,
            "content_type": "application/json",
            "body": json.dumps([o.to_dict() for o in orders]),
        }

    def render_error(self, message, status_code=400):
        """Render an error message as a JSON response dictionary."""
        return {
            "status_code": status_code,
            "content_type": "application/json",
            "body": json.dumps({"error": message}),
        }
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
