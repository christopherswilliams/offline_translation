from __future__ import annotations

SUPPORTED_FIELD_TYPES = {
    "Data", "Small Text", "Text", "Long Text", "Text Editor", "Code", "Markdown Editor"
}


def get_doctype_configuration(reference_doctype: str):
    import frappe

    names = frappe.get_all(
        "Translation DocType Configuration",
        filters={"reference_doctype": reference_doctype, "enabled": 1},
        pluck="name",
        limit=1,
    )
    return frappe.get_doc("Translation DocType Configuration", names[0]) if names else None


def resolve_source_language(config, doc, content: str) -> str | None:
    mode = config.source_language_mode or "Automatic"
    if mode == "Document Field":
        return doc.get(config.source_language_field)
    if mode == "Fixed":
        return config.source_language
    if mode == "Global Default":
        return _settings_value("default_source_language") or None
    return None


def target_languages(config) -> list[str]:
    configured = [row.language for row in config.target_languages if row.enabled]
    if configured:
        return configured
    settings = _settings_doc()
    return [row.language for row in settings.target_languages if row.enabled]


def _settings_doc():
    import frappe
    return frappe.get_cached_doc("Translation Settings")


def _settings_value(fieldname):
    return _settings_doc().get(fieldname)
