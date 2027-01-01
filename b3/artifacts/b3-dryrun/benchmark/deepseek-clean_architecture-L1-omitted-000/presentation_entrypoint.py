"""Small runnable entrypoint demonstrating the registration feature."""

from __future__ import annotations

from presentation_composition_root import build_registration_api


def main() -> None:
    api = build_registration_api()

    status, body = api.post_register({
        "email": "ada@example.com",
        "password": "supersecret",
        "display_name": "Ada Lovelace",
    })
    print(status, body)

    if status == 201:
        status2, body2 = api.get_user(body["user_id"])
        print(status2, body2)

    status3, body3 = api.post_register({
        "email": "ada@example.com",
        "password": "supersecret",
        "display_name": "Ada Lovelace",
    })
    print(status3, body3)


if __name__ == "__main__":
    main()