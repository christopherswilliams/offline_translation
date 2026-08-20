from offline_translation.core.content_hash import content_hash


def test_hash_normalizes_newlines_and_unicode_composition():
    assert content_hash("café\r\n") == content_hash("cafe\u0301\n")


def test_hash_changes_when_source_changes():
    assert content_hash("Hello world") != content_hash("Hello beautiful world")
