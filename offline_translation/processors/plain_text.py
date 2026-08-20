from offline_translation.core.placeholder_protection import protect_placeholders

from .base import ContentProcessor, TranslateCallable


class PlainTextProcessor(ContentProcessor):
    def process(self, content: str, translate: TranslateCallable) -> str:
        if not content or not content.strip():
            return content
        protected = protect_placeholders(content)
        return protected.restore(translate(protected.text))
