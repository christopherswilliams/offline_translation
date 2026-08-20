from __future__ import annotations

from offline_translation.core.exceptions import (
    ProviderUnavailableError,
    UnsupportedLanguagePairError,
)

from .base import TranslationProvider, TranslationResult


class ArgosProvider(TranslationProvider):
    """Lazy Argos Translate adapter. Model downloads are never initiated here."""

    provider_name = "argos"

    @staticmethod
    def _module():
        try:
            import argostranslate.translate as argos_translate
        except ImportError as exc:
            raise ProviderUnavailableError(
                "Argos Translate is not installed. Install the app's 'argos' optional dependency."
            ) from exc
        return argos_translate

    def _languages(self):
        return self._module().get_installed_languages()

    def get_supported_pairs(self) -> set[tuple[str, str]]:
        pairs = set()
        for source in self._languages():
            for target in source.translations_from:
                pairs.add((source.code, target.to_lang.code))
        return pairs

    def translate(self, text: str, source_language: str, target_language: str) -> TranslationResult:
        for source in self._languages():
            if source.code != source_language:
                continue
            for translation in source.translations_from:
                if translation.to_lang.code == target_language:
                    return TranslationResult(
                        text=translation.translate(text),
                        provider=self.provider_name,
                        model=getattr(translation, "package_version", None),
                    )
        raise UnsupportedLanguagePairError(
            f"No installed Argos model for {source_language} -> {target_language}"
        )
