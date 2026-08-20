import pytest

from offline_translation.core.exceptions import ContentValidationError
from offline_translation.processors.html import HTMLProcessor
from offline_translation.processors.plain_text import PlainTextProcessor


def translated(text):
    return {"Hello": "Здравейте", "Customer": "клиент", "Visit": "Посетете"}.get(text, text)


def test_plain_text_preserves_jinja_placeholder():
    result = PlainTextProcessor().process("Hello {{ customer }}", lambda text: "Здравей __OFFLINE_TRANSLATION_TOKEN_0000__")
    assert result == "Здравей {{ customer }}"


def test_html_translates_text_nodes_and_preserves_structure_attributes_and_literals():
    source = '<p class="lead">Hello <strong>Customer</strong>.</p><a href="/contact">Visit</a><code>Hello</code>'
    result = HTMLProcessor().process(source, translated)
    assert result == '<p class="lead">Здравейте <strong>клиент</strong>.</p><a href="/contact">Посетете</a><code>Hello</code>'


def test_html_rejects_unbalanced_structure():
    with pytest.raises(ContentValidationError):
        HTMLProcessor().process("<p>Hello", translated)
