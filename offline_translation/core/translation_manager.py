from __future__ import annotations

from dataclasses import dataclass
from itertools import pairwise
from time import monotonic

from offline_translation.core.content_hash import content_hash
from offline_translation.core.language_detector import LanguageDetector
from offline_translation.core.translation_router import TranslationRouter
from offline_translation.processors.factory import get_processor
from offline_translation.providers.base import TranslationResult
from offline_translation.providers.registry import get_provider


@dataclass(frozen=True)
class ManagedTranslation:
    translated_content: str
    source_language: str
    target_language: str
    source_content_hash: str
    provider: str
    model: str | None
    route: tuple[str, ...]
    duration_ms: int


class TranslationManager:
    def __init__(self, provider_name: str = "argos"):
        self.provider = get_provider(provider_name)
        self.router = TranslationRouter(self.provider)

    def translate_text(
        self,
        content: str,
        target_language: str,
        *,
        source_language: str | None = None,
        fieldtype: str | None = None,
        translate_html: bool = False,
        allow_pivot: bool = True,
        pivot_language: str = "en",
    ) -> ManagedTranslation:
        if not isinstance(content, str) or not content.strip():
            raise ValueError("Content must be a non-empty string")
        source = source_language or LanguageDetector().detect(content).language
        route = self.router.route(
            source, target_language, allow_pivot=allow_pivot, pivot_language=pivot_language
        )
        started = monotonic()
        last_result = TranslationResult(content, self.provider.provider_name)

        def translate_segment(segment: str) -> str:
            nonlocal last_result
            translated = segment
            for route_source, route_target in pairwise(route):
                last_result = self.provider.translate(translated, route_source, route_target)
                translated = last_result.text
            return translated

        translated = get_processor(fieldtype, translate_html).process(content, translate_segment)
        return ManagedTranslation(
            translated_content=translated,
            source_language=source,
            target_language=target_language,
            source_content_hash=content_hash(content),
            provider=last_result.provider,
            model=last_result.model,
            route=tuple(route),
            duration_ms=round((monotonic() - started) * 1000),
        )
