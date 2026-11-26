import json
import os

DATA_FILE = os.path.join(os.path.dirname(__file__), "../data/users.json")

def _ensure_data_file():
    os.makedirs(os.path.dirname(DATA_FILE), exist_ok=True)
    if not os.path.exists(DATA_FILE):
        with open(DATA_FILE, "w") as f:
            json.dump([], f)

def get_users() -> list[dict]:
    _ensure_data_file()
    with open(DATA_FILE, "r") as f:
        return json.load(f)

def save_user(user: dict) -> dict: 
    users = get_users()
    users.append(user)
    with open(DATA_FILE, "w") as f:
        json.dump(users, f, indent=2)
    return user

def find_user(user_id: str) -> dict | None:
    return next((u for u in get_users() if u.get("id") == user_id), None)