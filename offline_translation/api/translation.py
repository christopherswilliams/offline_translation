from __future__ import annotations

import json

import frappe
from frappe import _
from frappe.utils import cint

from offline_translation.core.content_hash import content_hash
from offline_translation.core.document_service import request_document_translation
from offline_translation.core.translation_manager import TranslationManager


def _list(value):
    if value is None:
        return None
    if isinstance(value, str):
        value = json.loads(value)
    if not isinstance(value, list) or not all(isinstance(item, str) for item in value):
        frappe.throw(_("Expected a list of strings"))
    return value


@frappe.whitelist()
def translate_text(content, target_language, source_language=None, fieldtype=None, translate_html=0):
    frappe.only_for(("Translation User", "Translation Editor", "Translation Manager"))
    settings = frappe.get_cached_doc("Translation Settings")
    result = TranslationManager(settings.default_provider or "argos").translate_text(
        content,
        target_language,
        source_language=source_language,
        fieldtype=fieldtype,
        translate_html=bool(cint(translate_html)),
        allow_pivot=bool(settings.allow_pivot_translation),
        pivot_language=settings.pivot_language or "en",
    )
    return result.__dict__


@frappe.whitelist()
def translate_document(doctype, name, target_languages=None, fields=None, background=1):
    frappe.only_for(("Translation User", "Translation Editor", "Translation Manager"))
    tasks = request_document_translation(
        doctype,
        name,
        requested_languages=_list(target_languages),
        requested_fields=_list(fields),
        enqueue=bool(cint(background)),
    )
    return {"status": "queued" if cint(background) else "completed", "tasks": tasks}


@frappe.whitelist()
def translate_field(doctype, name, fieldname, target_languages, background=1):
    return translate_document(doctype, name, target_languages, json.dumps([fieldname]), background)


@frappe.whitelist()
def get_translation(doctype, name, fieldname, target_language, include_outdated=0):
    source_doc = frappe.get_doc(doctype, name)
    source_doc.check_permission("read")
    filters = {
        "reference_doctype": doctype,
        "reference_name": name,
        "reference_fieldname": fieldname,
        "target_language": target_language,
    }
    statuses = ["Completed", "Approved", "Needs Review"]
    if cint(include_outdated):
        statuses.append("Outdated")
    filters["translation_status"] = ("in", statuses)
    records = frappe.get_all(
        "Document Translation", filters=filters,
        fields=["name", "translated_content", "source_content_hash", "translation_status",
                "source_language", "target_language", "translation_provider", "translation_route"],
        order_by="modified desc", limit=1,
    )
    if not records:
        return None
    record = records[0]
    record["is_current"] = record.source_content_hash == content_hash(source_doc.get(fieldname))
    if not record["is_current"] and not cint(include_outdated):
        return None
    return record


@frappe.whitelist()
def get_document_translations(doctype, name):
    frappe.get_doc(doctype, name).check_permission("read")
    return frappe.get_all(
        "Document Translation",
        filters={"reference_doctype": doctype, "reference_name": name},
        fields=["name", "reference_fieldname", "source_language", "target_language",
                "translation_status", "translated_on", "translation_provider"],
        order_by="reference_fieldname, target_language",
    )


@frappe.whitelist()
def approve_translation(name):
    frappe.only_for(("Translation Reviewer", "Translation Manager"))
    record = frappe.get_doc("Document Translation", name)
    record.check_permission("write")
    if record.translation_status not in {"Completed", "Needs Review", "Manually Edited"}:
        frappe.throw(_("Only completed translations can be approved"))
    record.translation_status = "Approved"
    record.reviewed_by = frappe.session.user
    record.reviewed_on = frappe.utils.now()
    record.save()
    return {"name": record.name, "status": record.translation_status}


@frappe.whitelist()
def retranslate(name, background=1):
    frappe.only_for(("Translation Editor", "Translation Manager"))
    record = frappe.get_doc("Document Translation", name)
    frappe.get_doc(record.reference_doctype, record.reference_name).check_permission("read")
    tasks = request_document_translation(
        record.reference_doctype,
        record.reference_name,
        requested_languages=[record.target_language],
        requested_fields=[record.reference_fieldname],
        enqueue=bool(cint(background)),
        force=True,
    )
    return {"status": "queued" if cint(background) else "completed", "tasks": tasks}

@frappe.whitelist()
def get_doctype_translation_options(doctype):
    from offline_translation.core.configuration import get_doctype_configuration, target_languages
    config = get_doctype_configuration(doctype)
    if not config:
        return {"enabled": False}
    return {
        "enabled": True,
        "fields": [
            {"fieldname": row.fieldname, "label": frappe.get_meta(doctype).get_label(row.fieldname)}
            for row in config.translatable_fields if row.enabled
        ],
        "target_languages": target_languages(config),
        "display_mode": config.display_mode,
    }
