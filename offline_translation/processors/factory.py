from .html import HTMLProcessor
from .plain_text import PlainTextProcessor

HTML_FIELD_TYPES = {"Text Editor", "HTML Editor"}


def get_processor(fieldtype: str | None = None, translate_html: bool = False):
    if translate_html or fieldtype in HTML_FIELD_TYPES:
        return HTMLProcessor()
    return PlainTextProcessor()
