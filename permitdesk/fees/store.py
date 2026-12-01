from pathlib import Path
from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parent.parent / ".env")
import os
from pymongo import MongoClient

DEFAULT_TARIFFS = [
    {"tier": "residential", "base_fee": 10000, "rate_per_sqm": 500},
    {"tier": "commercial", "base_fee": 25000, "rate_per_sqm": 1200},
]


def _get_collection():
    mongo_uri = os.getenv("MONGODB_URI", "mongodb://127.0.0.1:27017")
    db_name = os.getenv("FEES_DB_NAME", "permitdesk_fees")
    client = MongoClient(mongo_uri, serverSelectionTimeoutMS=5000)
    return client[db_name]["tariffs"]


def _ensure_default_tariffs(col):
    if col.count_documents({}) == 0:
        col.insert_many([dict(t) for t in DEFAULT_TARIFFS])


def load_tariffs():
    col = _get_collection()
    _ensure_default_tariffs(col)
    return list(col.find({}, {"_id": 0}))


def calculate_fee_fcfa(floor_area_sqm: float, tier: str = "residential") -> float:
    tariffs = load_tariffs()
    selected_tariff = next((t for t in tariffs if t["tier"] == tier), tariffs[0])
    total_fee = selected_tariff["base_fee"] + (selected_tariff["rate_per_sqm"] * floor_area_sqm)
    return total_fee