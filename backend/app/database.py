import os
from pathlib import Path

from dotenv import load_dotenv
from pymongo import MongoClient
from pymongo.errors import PyMongoError


_client: MongoClient | None = None
_candidates_collection = None


def load_database_settings() -> tuple[str, str]:
    backend_directory = Path(__file__).resolve().parent.parent
    load_dotenv(backend_directory / ".env", override=False)

    mongo_uri = os.getenv("MONGODB_URI")
    mongo_db_name = os.getenv("MONGODB_DB_NAME")
    if not mongo_uri or not mongo_db_name:
        raise RuntimeError(
            "MONGODB_URI and MONGODB_DB_NAME must be configured."
        )
    return mongo_uri, mongo_db_name


def connect_database() -> None:
    global _client, _candidates_collection

    mongo_uri, mongo_db_name = load_database_settings()
    client = MongoClient(mongo_uri, serverSelectionTimeoutMS=5000)
    try:
        client.admin.command("ping")
    except PyMongoError:
        client.close()
        raise

    _client = client
    _candidates_collection = client[mongo_db_name]["candidates"]


def close_database() -> None:
    global _client, _candidates_collection

    if _client is not None:
        _client.close()
    _client = None
    _candidates_collection = None


def get_candidates_collection():
    return _candidates_collection
