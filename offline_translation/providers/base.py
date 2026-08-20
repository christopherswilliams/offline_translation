from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass(frozen=True)
class LanguageDetection:
    language: str
    confidence: float | None = None


@dataclass(frozen=True)
class TranslationResult:
    text: str
    provider: str
    model: str | None = None


class TranslationProvider(ABC):
    """Interface implemented by local translation engines."""

    provider_name = "base"

    def detect_language(self, text: str) -> LanguageDetection:
        raise NotImplementedError

    @abstractmethod
    def get_supported_pairs(self) -> set[tuple[str, str]]:
        raise NotImplementedError

    def get_supported_languages(self) -> set[str]:
        return {language for pair in self.get_supported_pairs() for language in pair}

    def can_translate(self, source_language: str, target_language: str) -> bool:
        return (source_language, target_language) in self.get_supported_pairs()

    @abstractmethod
    def translate(self, text: str, source_language: str, target_language: str) -> TranslationResult:
        raise NotImplementedError
