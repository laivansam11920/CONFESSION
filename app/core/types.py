from typing import Any, Optional, Mapping
from pymongo.synchronous.cursor import Cursor

# func: get_data_mongo() || /app/utils/confession/get_data_mongo.py
type GetDataResult[_DocumentType: Mapping[str, Any]] = Optional[_DocumentType] | Cursor[
    _DocumentType
]
