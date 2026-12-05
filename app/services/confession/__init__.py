from app.core.db import get_database
from app.core.types import ItemsOfConfessionData, AllowCollection, ConfessionFieldPath
from app.models.confession import ConfessionDataSchema

from typing import Any, get_args, Optional
from dataclasses import asdict


# TEST
class Confession:
    """Provide lightweight single-confession operations on a MongoDB collection.

    Scoped to a single confession record matched by `filters` and `name_collection`.

    Examples:
        >>> cfs = Confession(filters={"cfs_id": "1234"})
        >>> content = cfs["cfs_content"]  # Fetch a specific field
        >>> del cfs["cfs_id"]             # Unset a field on the matched document
        >>> new_filter = cfs.append(data) # Insert a new record and get a filter dict
    """

    collection: str
    filters: Optional[dict[str, Any]]

    def __init__(
        self,
        filters: Optional[dict[str, Any]],
        name_collection: AllowCollection = "docs",
    ) -> None:
        """Initialize a single-confession accessor with query filters and target collection.

        Args:
            filters: Non-empty dictionary used to locate the target confession document.
            name_collection: Target MongoDB collection name. Defaults to `"docs"`.

        Raises:
            ValueError: If `filters` is empty/None or `name_collection` is not allowed.
            TypeError: If `filters` is not a `dict`.
        """

        if not filters:
            raise ValueError("No filters provided")

        if not isinstance(filters, dict):
            raise TypeError("filters must be a dict")

        if name_collection not in (
            VALID_COLLECTION := get_args(AllowCollection.__value__)
        ):
            raise ValueError(
                f"Invalid collection: {name_collection}. Expected one of {VALID_COLLECTION}"
            )

        self.db = get_database()
        self.collection = name_collection
        self.filters = filters

    def __getitem__(self, item: ItemsOfConfessionData) -> Any:
        """Retrieve a single projected field from the first matching confession document.

        Excludes `_id` and projects only the requested `item` field.

        Args:
            item: Allowed field name from `ItemsOfConfessionData`.

        Returns:
            A dictionary containing the requested field if a document matches, or `None` otherwise.

        Raises:
            ValueError: If `filters` is missing or empty.
            KeyError: If `item` is not a valid field name.
        """

        if not self.filters:
            raise ValueError("`filters` is required for __getitem__().")

        if item not in (VALID_ITEMS := get_args(ItemsOfConfessionData.__value__)):
            raise KeyError(f"Invalid item: {item}. Expected one of {VALID_ITEMS}")

        return self.db[self.collection].find_one(
            filter=self.filters,
            projection={"_id": 0, item: 1},
        )

    def __delitem__(self, key: ConfessionFieldPath) -> None:
        """Remove a single field (`$unset`) from the document matching `self.filters`.

        Args:
            key: Top-level field name or dot-separated nested path (e.g. ``"cfs_data.example.id"``).

        Raises:
            ValueError: If `filters` is `None`.
            KeyError: If `key` is not a valid field name.

        Examples:
            >>> cfs_test = Confession(filters={"cfs_id": "1234"})
            >>> del cfs_test["cfs_id"]  # Case 1: Top-level field
            >>> del cfs_test["cfs_data.example.id"]  # Case 2: Nested field via dot notation
        """

        if self.filters is None:
            raise ValueError("`filters` is required for __delitem__().")

        if key not in (VALID_ITEMS := get_args(ConfessionFieldPath.__value__)):
            raise KeyError(f"Invalid item: {key!r}. Expected one of {VALID_ITEMS}")

        self.db[self.collection].update_one(
            filter=self.filters,
            update={
                "$unset": {
                    key: "",
                }
            },
        )

    def append(self, cfs_data: ConfessionDataSchema, /) -> dict[str, str]:
        """Insert a new confession into the collection and return a filter by `cfs_id`.

        Args:
            cfs_data: Positional-only `ConfessionDataSchema` instance to serialize and insert.

        Returns:
            A new filter dictionary (`{"cfs_id": cfs_data.cfs_id}`) for subsequent lookups.

        Raises:
            TypeError: If `cfs_data` is not an instance of `ConfessionDataSchema`.
        """

        if not isinstance(cfs_data, ConfessionDataSchema):
            raise TypeError("cfs_data must be a ConfessionDataSchema")

        self.db.docs.insert_one(asdict(cfs_data))  # TODO: docs -> [name_collection]

        return {"cfs_id": cfs_data.cfs_id}  # New fiter

    def exists(self) -> bool:
        """Check whether at least one confession document matches `self.filters`.

        Returns:
            `True` if a matching document exists, otherwise `False`.

        Raises:
            ValueError: If `filters` is missing or empty.
        """

        if not self.filters:
            raise ValueError("`filters` is required for exist().")

        return (
            self.db[self.collection].find_one(
                filter=self.filters,
                projection={"_id": 1},
            )
            is not None
        )

    def delete_one(self) -> int:
        """Delete the first confession document matching `self.filters`.

        Returns:
            The number of deleted documents (`0` or `1`).

        Raises:
            ValueError: If `filters` is `None`.
        """

        if self.filters is None:
            raise ValueError("`filters` is required for delete_one().")

        result = self.db[self.collection].delete_one(
            filter=self.filters,
        )

        return result.deleted_count

