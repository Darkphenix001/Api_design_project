import json
import os

DATA_FILE = os.path.join(os.path.dirname(__file__), "../data/inspections.json")

def _ensure_data_file():
    os.makedirs(os.path.dirname(DATA_FILE), exist_ok=True)
    if not os.path.exists(DATA_FILE):
        with open(DATA_FILE, "w") as f:
            json.dump([], f)

def get_inspections() -> list[dict]:
    _ensure_data_file()
    with open(DATA_FILE, "r") as f:
        return json.load(f)

def save_inspection(record: dict) -> dict:
    items = get_inspections()
    items.append(record)
    with open(DATA_FILE, "w") as f:
        json.dump(items, f, indent=2)
    return record

def find_inspection(inspection_id: str) -> dict | None:
    return next((i for i in get_inspections() if i.get("id") == inspection_id), None)

def update_inspection(inspection_id: str, updated: dict) -> bool:
    items = get_inspections()
    for idx, item in enumerate(items):
        if item.get("id") == inspection_id:
            items[idx] = updated
            with open(DATA_FILE, "w") as f:
                json.dump(items, f, indent=2)
            return True
    return False