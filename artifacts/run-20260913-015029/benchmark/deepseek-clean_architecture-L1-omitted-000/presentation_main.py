"""Composition root: wires the layers together and runs a demo flow."""
from application_service import UserService
from infrastructure_store import InMemoryUserRepository
from presentation_api import UserApi


def build_api() -> UserApi:
    """Compose the object graph and return a ready-to-use API facade."""
    repository = InMemoryUserRepository()
    service = UserService(repository)
    return UserApi(service)


if __name__ == "__main__":
    api = build_api()

    print(api.post_register({
        "user_id": "u1",
        "name": "Ada Lovelace",
        "email": "ada@example.com",
    }))
    print(api.post_register({
        "user_id": "u1",
        "name": "Duplicate",
        "email": "dup@example.com",
    }))
    print(api.get_user("u1"))
    print(api.post_deactivate("u1"))
    print(api.get_users())