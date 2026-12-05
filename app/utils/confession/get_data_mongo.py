from pymongo.database import Database

from typing import Any

from app.core.db import get_database
from app.core.types import GetDataResult

__all__ = ["get_data_mongo"]


def get_data_mongo(
    collection_name: str = "",
    mode: str = "find_one",
    data: dict | None = None,
    filters: dict | None = None,
    *args,
    **kwargs,
) -> GetDataResult:
    """Query documents from a MongoDB collection.

    Args:
        collection_name: Target MongoDB collection name (cannot be empty).
        mode: Query mode, either ``"find_one"`` or ``"find"`` (default: ``"find_one"``).
        data: Query filter document passed to MongoDB (required; cannot be ``None``).
        filters: Projection document specifying fields to include or exclude
            (default: ``{"_id": 0}``).
        *args: Additional positional arguments reserved for future extensions.
        **kwargs: Additional keyword arguments reserved for future extensions.

    Returns:
        A single matching document (dict or ``None``) when ``mode="find_one"``,
        or a cursor/result matching ``GetDataResult`` when ``mode="find"``.

    Raises:
        ValueError: If ``collection_name`` is empty, ``data`` is ``None``, or
            ``mode`` is not ``"find"`` or ``"find_one"``.

    Example:
        doc = get_data_mongo(
            collection_name="users",
            mode="find_one",
            data={"email": "laivansam11920@gmail.com"}
        )
    """
    db: Database[Any] = get_database()

    if not collection_name:
        raise ValueError("Missing required argument: 'db_name'")

    if data is None:
        raise ValueError("Missing required argument: 'data'")

    if mode not in ("find", "find_one"):
        raise ValueError(f"Invalid mode: '{mode}'. Expected 'find' or 'find_one'")

    if filters is None:
        filters = {"_id": 0}

    collection = db[collection_name]

    if mode == "find_one":
        return collection.find_one(data, filters)

    return collection.find(data, filters)
