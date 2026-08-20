from __future__ import annotations

from offline_translation.providers.base import LanguageDetection

from .exceptions import TranslationError


class LanguageDetector:
    """Offline language detector with no network fallback."""

    def detect(self, text: str) -> LanguageDetection:
        if not text or not text.strip():
            raise TranslationError("Cannot detect the language of empty content")
        try:
            from langdetect import detect_langs
        except ImportError as exc:
            raise TranslationError(
                "Automatic detection requires the optional 'langdetect' dependency"
            ) from exc
        try:
            match = detect_langs(text)[0]
            return LanguageDetection(match.lang, float(match.prob))
        except Exception as exc:
            raise TranslationError("Offline language detection failed") from exc
