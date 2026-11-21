import json
import os
from datetime import datetime

DATA_FILE = os.path.join(os.path.dirname(__file__), "../data/applications.json")

def _ensure_data_file():
    os.makedirs(os.path.dirname(DATA_FILE), exist_ok=True)
    if not os.path.exists(DATA_FILE):
        with open(DATA_FILE, "w") as f:
            json.dump([], f)

def get_all_applications():
    _ensure_data_file()
    with open(DATA_FILE, "r") as f:
        return json.load(f)

def save_application(app_data: dict):
    apps = get_all_applications()
    apps.append(app_data)
    with open(DATA_FILE, "w") as f:
        json.dump(apps, f, indent=2)

def find_application_by_id(app_id: str):
    apps = get_all_applications()
    for app in apps:
        if app.get("id") == app_id:
            return app
    return None

def update_application_in_store(app_id: str, updated_data: dict):
    apps = get_all_applications()
    updated = False
    for i, app in enumerate(apps):
        if app.get("id") == app_id:
            apps[i] = updated_data
            updated = True
            break
    if updated:
        with open(DATA_FILE, "w") as f:
            json.dump(apps, f, indent=2)
    return updated