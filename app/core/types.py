from typing import Any, Optional, Mapping, Literal
from pymongo.synchronous.cursor import Cursor

# func: get_data_mongo() || /app/utils/confession/get_data_mongo.py
type GetDataResult[_DocumentType: Mapping[str, Any]] = Optional[_DocumentType] | Cursor[
    _DocumentType
]

# TODO: thêm đầy đủ các mục trong database ở ItemsOfConfessionData để không phải dùng

type ItemsOfConfessionData = Literal["cfs_id", "cfs_content", "created_at"]
type ConfessionFieldPath = ItemsOfConfessionData | str
type AllowCollection = Literal["docs"]
