from app.core.db import get_database
from app.core.types import ItemsOfConfessionData, AllowCollection

from typing import Any, get_args, Optional


# TEST
class Confession:
    """Truy xuất nhanh dữ liệu confession theo bộ lọc (`filters`) và tên field (`item`).

    For example:
        >>> cfs = Confession(filters={"cfs_id": "1234"})
        >>> content = cfs["cfs_content"]
    """

    collection: str
    filters: Optional[dict[str, Any]]

    def __init__(
        self,
        filters: Optional[dict[str, Any]],
        name_collection: AllowCollection = "docs",
    ) -> None:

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
        """

        Args:
            item: ItemsOfConfessionData

        Returns: Confession

        Raises: KeyError

        """

        if item not in (VALID_ITEMS := get_args(ItemsOfConfessionData.__value__)):
            raise KeyError(f"Invalid item: {item}. Expected one of {VALID_ITEMS}")

        return self.db[self.collection].find_one(
            filter=self.filters,
            projection={"_id": 0, item: 1},
        )

    def __delitem__(self, key): ...

    def append(self): ...

a = Confession({"content": {}})

print(a["cfs_id"])
