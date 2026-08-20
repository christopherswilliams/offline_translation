import hashlib
import unicodedata


def normalize_content(content: str | None) -> str:
    """Normalize encoding/newlines while retaining meaningful whitespace."""
    if content is None:
        return ""
    return unicodedata.normalize("NFC", str(content)).replace("\r\n", "\n").replace("\r", "\n")


def content_hash(content: str | None) -> str:
    return hashlib.sha256(normalize_content(content).encode("utf-8")).hexdigest()
