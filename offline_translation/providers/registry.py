from __future__ import annotations

from functools import lru_cache

from offline_translation.core.exceptions import ProviderUnavailableError

from .argos import ArgosProvider
from .base import TranslationProvider

_PROVIDER_CLASSES = {"argos": ArgosProvider}


@lru_cache(maxsize=8)
def get_provider(name: str) -> TranslationProvider:
    key = (name or "argos").strip().lower()
    provider_class = _PROVIDER_CLASSES.get(key)
    if not provider_class:
        raise ProviderUnavailableError(f"Unknown translation provider: {name}")
    return provider_class()


def register_provider(name: str, provider_class: type[TranslationProvider]) -> None:
    """Register an app-local provider extension during process initialization."""
    if not issubclass(provider_class, TranslationProvider):
        raise TypeError("provider_class must implement TranslationProvider")
    _PROVIDER_CLASSES[name.strip().lower()] = provider_class
    get_provider.cache_clear()
