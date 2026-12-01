from pathlib import Path
from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parent.parent / ".env")
import os
from pymongo import MongoClient


def _get_collection():
    mongo_uri = os.getenv("MONGODB_URI", "mongodb://127.0.0.1:27017")
    db_name = os.getenv("INSPECTIONS_DB_NAME", "permitdesk_inspections")
    client = MongoClient(mongo_uri, serverSelectionTimeoutMS=5000)
    return client[db_name]["inspections"]


def get_inspections() -> list[dict]:
    col = _get_collection()
    return list(col.find({}, {"_id": 0}))


def save_inspection(record: dict) -> dict:
    col = _get_collection()
    doc = {k: v for k, v in record.items() if k != "_id"}
    col.insert_one(doc)
    return dict(doc)


def find_inspection(inspection_id: str) -> dict | None:
    col = _get_collection()
    return col.find_one({"id": inspection_id}, {"_id": 0})


def update_inspection(inspection_id: str, updated: dict) -> bool:
    col = _get_collection()
    doc = {k: v for k, v in updated.items() if k != "_id"}
    result = col.replace_one({"id": inspection_id}, doc)
    return result.matched_count > 0