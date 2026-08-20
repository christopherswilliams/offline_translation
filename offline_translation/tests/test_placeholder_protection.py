import pytest

from offline_translation.core.exceptions import PlaceholderValidationError
from offline_translation.core.placeholder_protection import protect_placeholders


def test_protects_and_restores_supported_placeholders():
    source = "Dear {{ customer_name }}, invoice {invoice_no} totals {0:.2f} and %s."
    protected = protect_placeholders(source)
    assert "customer_name" not in protected.text
    assert protected.restore(protected.text) == source
    assert len(protected.tokens) == 4


def test_rejects_missing_placeholder_after_translation():
    protected = protect_placeholders("Hello {{ customer }} and {invoice}")
    with pytest.raises(PlaceholderValidationError):
        protected.restore("Bonjour __OFFLINE_TRANSLATION_TOKEN_0000__")


def test_rejects_duplicated_placeholder_after_translation():
    protected = protect_placeholders("Hello {name}")
    with pytest.raises(PlaceholderValidationError):
        protected.restore(protected.text + protected.text)
