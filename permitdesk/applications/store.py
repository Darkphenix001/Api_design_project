from pathlib import Path
from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parent.parent / ".env")
import os
from pymongo import MongoClient


def _get_collection():
    mongo_uri = os.getenv("MONGODB_URI", "mongodb://127.0.0.1:27017")
    db_name = os.getenv("APPLICATIONS_DB_NAME", "permitdesk_applications")
    client = MongoClient(mongo_uri, serverSelectionTimeoutMS=5000)
    return client[db_name]["applications"]


def get_all_applications():
    col = _get_collection()
    return list(col.find({}, {"_id": 0}))


def save_application(app_data: dict):
    col = _get_collection()
    doc = {k: v for k, v in app_data.items() if k != "_id"}
    col.insert_one(doc)


def find_application_by_id(app_id: str):
    col = _get_collection()
    return col.find_one({"id": app_id}, {"_id": 0})


def update_application_in_store(app_id: str, updated_data: dict):
    col = _get_collection()
    doc = {k: v for k, v in updated_data.items() if k != "_id"}
    result = col.replace_one({"id": app_id}, doc)
    return result.matched_count > 0