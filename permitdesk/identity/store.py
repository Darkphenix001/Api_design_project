from pathlib import Path
from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parent.parent / ".env")
import os
from pymongo import MongoClient


def _get_collection():
    mongo_uri = os.getenv("MONGODB_URI", "mongodb://127.0.0.1:27017")
    db_name = os.getenv("IDENTITY_DB_NAME", "permitdesk_identity")
    client = MongoClient(mongo_uri, serverSelectionTimeoutMS=5000)
    return client[db_name]["users"]


def get_users() -> list[dict]:
    col = _get_collection()
    return list(col.find({}, {"_id": 0}))


def save_user(user: dict) -> dict:
    col = _get_collection()
    doc = {k: v for k, v in user.items() if k != "_id"}
    col.insert_one(doc)
    return dict(doc)


def find_user(user_id: str) -> dict | None:
    col = _get_collection()
    return col.find_one({"id": user_id}, {"_id": 0})