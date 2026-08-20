from __future__ import annotations

from abc import ABC, abstractmethod
from collections.abc import Callable

TranslateCallable = Callable[[str], str]


class ContentProcessor(ABC):
    @abstractmethod
    def process(self, content: str, translate: TranslateCallable) -> str:
        raise NotImplementedError
