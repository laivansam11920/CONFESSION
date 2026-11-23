from abc import ABC, abstractmethod


class GetCfs(ABC):

    @staticmethod
    @abstractmethod
    def get(cfs_id: str | None): ...
