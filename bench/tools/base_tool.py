import abc
from typing import Dict, Any


class BaseTool(abc.ABC):
    @staticmethod
    def call(*args, **kwargs):
        raise NotImplementedError

    @staticmethod
    def get_info() -> Dict[str, Any]:
        raise NotImplementedError