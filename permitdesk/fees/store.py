import json
import os

DATA_FILE = os.path.join(os.path.dirname(__file__), "../data/tariffs.json")

def _ensure_data_file():
    os.makedirs(os.path.dirname(DATA_FILE), exist_ok=True)
    if not os.path.exists(DATA_FILE):
        default_tariffs = [
            {"tier": "residential", "base_fee": 10000, "rate_per_sqm": 500},
            {"tier": "commercial", "base_fee": 25000, "rate_per_sqm": 1200}
        ]
        with open(DATA_FILE, "w") as f:
            json.dump(default_tariffs, f, indent=2)

def load_tariffs():
    _ensure_data_file()
    with open(DATA_FILE, "r") as f:
        return json.load(f)

def calculate_fee_fcfa(floor_area_sqm: float, tier: str = "residential") -> float:
    tariffs = load_tariffs()
    selected_tariff = next((t for t in tariffs if t["tier"] == tier), tariffs[0])
    total_fee = selected_tariff["base_fee"] + (selected_tariff["rate_per_sqm"] * floor_area_sqm)
    return total_fee