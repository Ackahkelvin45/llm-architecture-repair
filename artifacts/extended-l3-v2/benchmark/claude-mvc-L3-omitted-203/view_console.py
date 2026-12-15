"""Console-based View layer responsible for rendering data to the user."""

from view_presenter import UserPresenter, OrderPresenter


class ConsoleView:
    """Renders application results and errors to standard output."""

    def show_user(self, user):
        data = UserPresenter.to_dict(user)
        print(f"[USER REGISTERED] {data}")

    def show_order(self, order):
        data = OrderPresenter.to_dict(order)
        print(f"[ORDER PLACED] {data}")

    def show_message(self, message):
        print(f"[INFO] {message}")

    def show_error(self, message):
        print(f"[ERROR] {message}")