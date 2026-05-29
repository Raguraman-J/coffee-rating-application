# backend/database.py
"""MongoDB connection helper for the Coffee Rating App.

Provides a singleton MongoClient and a function to retrieve the
`coffees` collection from the `coffee_rating_db` database.
"""

import os
from pymongo import MongoClient

# ----------------------------------------------------------------------
# Configuration – can be overridden via the MONGO_URI environment variable.
# Example: export MONGO_URI="mongodb://user:pwd@host:27017/database"
# ----------------------------------------------------------------------
MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017")

_client = None

def get_client() -> MongoClient:
    """Return a singleton MongoClient instance.

    The client is created on first call and reused thereafter. pymongo handles
    connection pooling internally.
    """
    global _client
    if _client is None:
        _client = MongoClient(MONGO_URI)
    return _client

def get_collection():
    """Return the `coffees` collection from `coffee_rating_db`.

    MongoDB creates databases and collections lazily on first write, so no
    explicit creation is required.
    """
    db = get_client()["coffee_rating_db"]
    return db["coffees"]
