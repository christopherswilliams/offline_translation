from __future__ import annotations

APP_DOCTYPES = {
    "Translation Settings", "Translation Target Language", "Translation DocType Configuration",
    "Translation Field Configuration", "Document Translation", "Translation Job",
}


def on_document_update(doc, method=None):
    if doc.doctype in APP_DOCTYPES or getattr(doc.flags, "in_translation_hook", False):
        return
    _handle(doc, trigger="On Save")


def on_document_submit(doc, method=None):
    if doc.doctype not in APP_DOCTYPES:
        _handle(doc, trigger="On Submit")


def _handle(doc, trigger):
    from offline_translation.core.configuration import get_doctype_configuration
    config = get_doctype_configuration(doc.doctype)
    if not config or not config.auto_translate or config.translation_trigger != trigger:
        return
    changed = []
    previous = doc.get_doc_before_save()
    for field in config.translatable_fields:
        if field.enabled and (previous is None or previous.get(field.fieldname) != doc.get(field.fieldname)):
            changed.append(field.fieldname)
    if changed:
        from offline_translation.core.document_service import request_document_translation
        request_document_translation(doc.doctype, doc.name, requested_fields=changed, enqueue=True)
