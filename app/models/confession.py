from dataclasses import dataclass, field, fields
from uuid import uuid4
from datetime import datetime, timezone

__all__ = ["ConfessionDataSchema"]


@dataclass(kw_only=True, slots=True)
class ConfessionDataSchema:
    """
    name_collection: docs
    """

    cfs_id: str = field(default_factory=lambda: str(uuid4()))
    cfs_content: str
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))

    @property
    def get_id_str(self) -> str:
        return str(self.cfs_id)

    @classmethod
    def field_names(cls) -> list[str]:
        return [f.name for f in fields(cls)]
