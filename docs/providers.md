# Developing an offline provider

Subclass `offline_translation.providers.base.TranslationProvider` and implement:

```python
class LocalServiceProvider(TranslationProvider):
    provider_name = "local_service"

    def get_supported_pairs(self) -> set[tuple[str, str]]:
        ...

    def translate(self, text, source_language, target_language) -> TranslationResult:
        ...
```

Register the class during process initialization:

```python
from offline_translation.providers.registry import register_provider
register_provider("local_service", LocalServiceProvider)
```

For a production extension, add the provider name to settings validation through an app-owned extension rather than weakening offline checks. Providers must:

- never download a model during a user request;
- report stable language codes and installed pairs;
- raise a `TranslationError` subtype for expected failures;
- return provider and model attribution;
- preserve sentinel tokens exactly;
- set finite connection and execution timeouts;
- avoid logging source or translated content;
- never silently fall back to an external service.

Add contract tests for pair reporting, direct translation, unavailable models, timeout behavior, Unicode, and sentinel preservation.
