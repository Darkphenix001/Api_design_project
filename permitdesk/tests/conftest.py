import os
from pathlib import Path
from dotenv import load_dotenv
from pymongo import MongoClient
import pytest

load_dotenv(Path(__file__).resolve().parent.parent / ".env", override=True)

TEST_DB_MAP = {
    "APPLICATIONS_DB_NAME": "permitdesk_applications_test",
    "FEES_DB_NAME": "permitdesk_fees_test",
    "INSPECTIONS_DB_NAME": "permitdesk_inspections_test",
    "IDENTITY_DB_NAME": "permitdesk_identity_test",
}

for env_key, test_db_name in TEST_DB_MAP.items():
    os.environ[env_key] = test_db_name


@pytest.fixture(autouse=True)
def clean_test_databases():
    uri = os.environ.get("MONGODB_URI")
    client = MongoClient(uri, serverSelectionTimeoutMS=5000) if uri else MongoClient("mongodb://127.0.0.1:27017")
    for db_name in TEST_DB_MAP.values():
        db = client[db_name]
        for col_name in db.list_collection_names():
            db[col_name].delete_many({})
    yield
    for db_name in TEST_DB_MAP.values():
        db = client[db_name]
        for col_name in db.list_collection_names():
            db[col_name].delete_many({})
    client.close()