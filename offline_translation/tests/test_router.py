import pytest

from offline_translation.core.exceptions import UnsupportedLanguagePairError
from offline_translation.core.translation_router import TranslationRouter
from offline_translation.providers.base import TranslationProvider, TranslationResult


class FakeProvider(TranslationProvider):
    provider_name = "fake"

    def __init__(self, pairs):
        self.pairs = pairs

    def get_supported_pairs(self):
        return self.pairs

    def translate(self, text, source_language, target_language):
        return TranslationResult(text, self.provider_name)


def test_prefers_direct_route():
    router = TranslationRouter(FakeProvider({("bg", "en"), ("en", "de"), ("bg", "de")}))
    assert router.route("bg", "de") == ["bg", "de"]


def test_prefers_configured_pivot():
    router = TranslationRouter(FakeProvider({("bg", "en"), ("en", "ja")}))
    assert router.route("bg", "ja", pivot_language="en") == ["bg", "en", "ja"]


def test_fails_when_pivot_disabled():
    router = TranslationRouter(FakeProvider({("bg", "en"), ("en", "ja")}))
    with pytest.raises(UnsupportedLanguagePairError):
        router.route("bg", "ja", allow_pivot=False)
