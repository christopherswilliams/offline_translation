from offline_translation.core.translation_manager import TranslationManager
from offline_translation.providers.base import TranslationProvider, TranslationResult


class FakeProvider(TranslationProvider):
    provider_name = "fake"

    def get_supported_pairs(self):
        return {("en", "xx")}

    def translate(self, text, source_language, target_language):
        return TranslationResult(f"translated({text})", self.provider_name, "test-model")


def test_manager_protects_placeholders_and_records_metadata():
    manager = object.__new__(TranslationManager)
    manager.provider = FakeProvider()
    from offline_translation.core.translation_router import TranslationRouter
    manager.router = TranslationRouter(manager.provider)
    result = manager.translate_text("Hello {customer}", "xx", source_language="en")
    assert result.translated_content == "translated(Hello {customer})"
    assert result.route == ("en", "xx")
    assert result.provider == "fake"
    assert result.model == "test-model"
