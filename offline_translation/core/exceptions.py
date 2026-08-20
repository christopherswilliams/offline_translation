class TranslationError(Exception):
    """Base exception safe to expose as a translation failure."""


class ProviderUnavailableError(TranslationError):
    pass


class UnsupportedLanguagePairError(TranslationError):
    pass


class PlaceholderValidationError(TranslationError):
    pass


class ContentValidationError(TranslationError):
    pass
