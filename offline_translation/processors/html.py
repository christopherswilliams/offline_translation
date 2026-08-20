from __future__ import annotations

from html.parser import HTMLParser

from offline_translation.core.exceptions import ContentValidationError

from .base import ContentProcessor, TranslateCallable
from .plain_text import PlainTextProcessor


class _TranslatingHTMLParser(HTMLParser):
    def __init__(self, translate: TranslateCallable):
        super().__init__(convert_charrefs=False)
        self.translate = translate
        self.output: list[str] = []
        self.literal_depth = 0
        self.plain = PlainTextProcessor()
        self.open_tags: list[str] = []

    def handle_starttag(self, tag, attrs):
        self.output.append(self.get_starttag_text())
        lowered = tag.lower()
        if lowered not in {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "param", "source", "track", "wbr"}:
            self.open_tags.append(lowered)
        if lowered in {"script", "style", "code", "pre"}:
            self.literal_depth += 1

    def handle_startendtag(self, tag, attrs):
        self.output.append(self.get_starttag_text())

    def handle_endtag(self, tag):
        lowered = tag.lower()
        if not self.open_tags or self.open_tags[-1] != lowered:
            raise ContentValidationError(f"Unbalanced HTML closing tag: {tag}")
        self.open_tags.pop()
        self.output.append(f"</{tag}>")
        if lowered in {"script", "style", "code", "pre"}:
            self.literal_depth = max(0, self.literal_depth - 1)

    def handle_data(self, data):
        if self.literal_depth or not data.strip():
            self.output.append(data)
            return
        # Keep indentation outside translated text stable.
        leading = data[: len(data) - len(data.lstrip())]
        trailing = data[len(data.rstrip()) :]
        body = data.strip()
        self.output.append(leading + self.plain.process(body, self.translate) + trailing)

    def handle_entityref(self, name):
        self.output.append(f"&{name};")

    def handle_charref(self, name):
        self.output.append(f"&#{name};")

    def handle_comment(self, data):
        self.output.append(f"<!--{data}-->")

    def handle_decl(self, decl):
        self.output.append(f"<!{decl}>")

    def handle_pi(self, data):
        self.output.append(f"<?{data}>")


class HTMLProcessor(ContentProcessor):
    """Translate visible text nodes while preserving tags, attributes, and literal blocks."""

    def process(self, content: str, translate: TranslateCallable) -> str:
        parser = _TranslatingHTMLParser(translate)
        try:
            parser.feed(content)
            parser.close()
        except Exception as exc:
            if isinstance(exc, ContentValidationError):
                raise
            raise ContentValidationError("Could not safely process HTML content") from exc
        if parser.literal_depth or parser.open_tags:
            raise ContentValidationError("Unbalanced HTML element")
        return "".join(parser.output)
