from app.core.db import get_database
from app.core.types import ItemsOfConfessionData, AllowCollection
from app.models.confession import ConfessionDataSchema

from typing import Any, get_args, Optional
from collections.abc import Callable
from dataclasses import asdict
from functools import wraps

__all__ = ["Confession"]


# TEST
class Confession:

    collection: str
    filters: dict[ItemsOfConfessionData, Any]
    db: Any
    _data: dict | None

    def __init__(
        self,
        filters: dict[ItemsOfConfessionData, Any],
        name_collection: AllowCollection = "docs",
        db: Any = None,
    ) -> None:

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

        self.db = db if db is not None else get_database()
        self.collection = name_collection
        self.filters = filters
        self._data = self.db[self.collection].find_one(
            filter=self.filters,
        )

    @staticmethod
    def _check_filters(func: Callable):
        @wraps(func)
        def wrapper(instance: "Confession", *args, **kwargs):
            if not instance.filters:
                raise ValueError(f"`filters` is required for {func.__name__}().")
            return func(instance, *args, **kwargs)

        return wrapper

    @_check_filters
    def __getitem__(self, item: ItemsOfConfessionData) -> Optional[Any]:

        if item not in (VALID_ITEMS := get_args(ItemsOfConfessionData.__value__)):
            raise KeyError(f"Invalid item: {item}. Expected one of {VALID_ITEMS}")

        _data: dict = (
            self.db[self.collection].find_one(
                filter=self.filters,
                projection={"_id": 0, item: 1},
            )
            or {}
        )

        return _data.get(item)

    @_check_filters
    def __delitem__(self, key: ItemsOfConfessionData) -> None:

        if key not in (VALID_ITEMS := get_args(ItemsOfConfessionData.__value__)):
            raise KeyError(f"Invalid item: {key}. Expected one of {VALID_ITEMS}")

        self.db[self.collection].update_one(
            filter=self.filters,
            update={
                "$unset": {
                    key: "",
                }
            },
        )

    def append(
        self, cfs_data: ConfessionDataSchema, /, *args, **kwargs
    ) -> dict[str, str]:

        if not isinstance(cfs_data, ConfessionDataSchema):
            raise TypeError("cfs_data must be a ConfessionDataSchema")

        self.db[self.collection].insert_one(asdict(cfs_data))

        return {"cfs_id": cfs_data.cfs_id}

    @_check_filters
    def exists(self) -> bool:

        return (
            self.db[self.collection].find_one(
                filter=self.filters,
                projection={"_id": 1},
            )
            is not None
        )

    @_check_filters
    def delete(self) -> int:

        return (
            self.db[self.collection]
            .delete_one(
                filter=self.filters,
            )
            .deleted_count
        )

    @_check_filters
    def get(
        self,
        item: ItemsOfConfessionData,
        default: Optional[Any] = None,
        /,
        *args,
        **kwargs,
    ) -> Optional[Any]:

        if item not in (VALID_ITEMS := get_args(ItemsOfConfessionData.__value__)):
            raise KeyError(f"Invalid item: {item}. Expected one of {VALID_ITEMS}")

        _data: dict = (
            self.db[self.collection].find_one(
                filter=self.filters,
                projection={"_id": 0, item: 1},
            )
            or {}
        )

        return _data.get(item, default)
