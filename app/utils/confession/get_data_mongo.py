from typing import Any, Iterator
from pymongo.database import Database
from app.core.db import get_database

__all__ = ["get_data_mongo"]

def get_data_mongo(
    db_name: str = "",
    mode: str = "find_one",
    data: dict | None = None,
    filters: dict | None = None,
    *args, **kwargs,
) -> dict[str, Any] | list[dict[str, Any]] | Iterator[dict[str, Any]] | None:
    db: Database[Any] = get_database()

    if not db_name:
        raise ValueError("Missing required argument: 'db_name'")

    if data is None:
        raise ValueError("Missing required argument: 'data'")

    if mode not in ("find", "find_one"):
        raise ValueError(f"Invalid mode: '{mode}'. Expected 'find' or 'find_one'")

    if filters is None:
        filters = {"_id": 0}

    collection = db[db_name]

    if mode == "find_one":
        return collection.find_one(data, filters)

    return collection.find(data, filters)