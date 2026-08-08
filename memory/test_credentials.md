# BHUMI EAIMS – Test Credentials

All demo accounts are seeded via `python manage.py seed_demo_data`.

| Role           | Username        | Password           | Email                    |
|----------------|-----------------|--------------------|--------------------------|
| Super Admin    | `admin`         | `Admin123!@#`      | admin@bhumi.local        |
| Store Manager  | `store_manager` | `Manager123!@#`    | manager@bhumi.local      |
| Engineer       | `engineer`      | `Engineer123!@#`   | engineer@bhumi.local     |
| Management     | `management`    | `Manage123!@#`     | management@bhumi.local   |

The custom login form accepts either username OR email.

JWT tokens for the REST API:
`POST /api/v1/auth/token/` with `{"username": "...", "password": "..."}`.
