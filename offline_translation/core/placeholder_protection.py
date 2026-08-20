from __future__ import annotations

import re
from dataclasses import dataclass

from .exceptions import PlaceholderValidationError

# Jinja expressions/blocks/comments, Python/format placeholders, printf placeholders.
_TOKEN_RE = re.compile(
    r"({{.*?}}|{%.*?%}|{#.*?#}|(?<!{){(?:[A-Za-z_][\w.]*|\d+)(?:![rsa])?(?::[^{}]+)?}(?!})|%(?:\([^)]+\))?[#0\- +]?(?:\d+|\*)?(?:\.\d+)?[diouxXeEfFgGcrs%])",
    re.DOTALL,
)
_SENTINEL_RE = re.compile(r"__OFFLINE_TRANSLATION_TOKEN_(\d{4})__")


@dataclass(frozen=True)
class ProtectedText:
    text: str
    tokens: tuple[str, ...]

    def restore(self, translated: str) -> str:
        indexes = [int(match.group(1)) for match in _SENTINEL_RE.finditer(translated)]
        expected = list(range(len(self.tokens)))
        if sorted(indexes) != expected or len(indexes) != len(expected):
            raise PlaceholderValidationError("Translation changed or removed protected placeholders")
        result = translated
        for index, token in enumerate(self.tokens):
            result = result.replace(f"__OFFLINE_TRANSLATION_TOKEN_{index:04d}__", token)
        if _SENTINEL_RE.search(result):
            raise PlaceholderValidationError("Translation contains an unknown placeholder sentinel")
        return result


def protect_placeholders(text: str) -> ProtectedText:
    tokens: list[str] = []

    def replace(match: re.Match[str]) -> str:
        tokens.append(match.group(0))
        return f"__OFFLINE_TRANSLATION_TOKEN_{len(tokens) - 1:04d}__"

    return ProtectedText(_TOKEN_RE.sub(replace, text), tuple(tokens))
