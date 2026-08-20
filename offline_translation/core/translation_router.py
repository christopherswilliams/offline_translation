from __future__ import annotations

from collections import deque

from offline_translation.providers.base import TranslationProvider

from .exceptions import UnsupportedLanguagePairError


class TranslationRouter:
    def __init__(self, provider: TranslationProvider):
        self.provider = provider

    def route(
        self, source: str, target: str, *, allow_pivot: bool = True, pivot_language: str = "en"
    ) -> list[str]:
        if source == target:
            return [source]
        pairs = self.provider.get_supported_pairs()
        if (source, target) in pairs:
            return [source, target]
        if not allow_pivot:
            raise UnsupportedLanguagePairError(f"No direct model for {source} -> {target}")

        # Prefer the configured pivot, then find the shortest route (maximum two hops).
        if (source, pivot_language) in pairs and (pivot_language, target) in pairs:
            return [source, pivot_language, target]
        queue = deque([(source, [source])])
        while queue:
            current, path = queue.popleft()
            if len(path) >= 3:
                continue
            for pair_source, pair_target in sorted(pairs):
                if pair_source != current or pair_target in path:
                    continue
                next_path = [*path, pair_target]
                if pair_target == target:
                    return next_path
                queue.append((pair_target, next_path))
        raise UnsupportedLanguagePairError(f"No installed route for {source} -> {target}")
