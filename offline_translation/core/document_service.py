from __future__ import annotations

from offline_translation.core.configuration import (
    get_doctype_configuration,
    resolve_source_language,
    target_languages,
)
from offline_translation.core.repository import TranslationRepository


def request_document_translation(
    reference_doctype: str,
    reference_name: str,
    requested_languages: list[str] | None = None,
    requested_fields: list[str] | None = None,
    enqueue: bool = True,
    force: bool = False,
):
    import frappe
    doc = frappe.get_doc(reference_doctype, reference_name)
    doc.check_permission("read")
    config = get_doctype_configuration(reference_doctype)
    if not config:
        frappe.throw(f"Translation is not configured for {reference_doctype}")
    languages = requested_languages or target_languages(config)
    allowed_fields = {row.fieldname: row for row in config.translatable_fields if row.enabled}
    if requested_fields:
        unknown = set(requested_fields) - set(allowed_fields)
        if unknown:
            frappe.throw(f"Fields are not configured for translation: {', '.join(sorted(unknown))}")
        allowed_fields = {field: allowed_fields[field] for field in requested_fields}

    tasks = []
    repository = TranslationRepository()
    for fieldname, field_config in allowed_fields.items():
        content = doc.get(fieldname)
        if not isinstance(content, str) or not content.strip():
            continue
        source_language = field_config.source_language or resolve_source_language(config, doc, content)
        for target in languages:
            if target == source_language:
                continue
            record = repository.upsert_pending(
                reference_doctype=reference_doctype,
                reference_name=reference_name,
                fieldname=fieldname,
                source_content=content,
                source_language=source_language,
                target_language=target,
            )
            if record.last_manually_edited_on and not (force or field_config.overwrite_manual_translations):
                record.translation_status = "Outdated" if record.flags.source_changed else "Manually Edited"
                record.save(ignore_permissions=True)
                tasks.append({"translation": record.name, "status": "preserved_manual"})
                continue
            if enqueue:
                job = frappe.enqueue(
                    "offline_translation.tasks.translation_jobs.process_translation",
                    queue=_queue_name(config.translation_priority),
                    translation_name=record.name,
                    enqueue_after_commit=True,
                    job_id=f"offline-translation-{record.name}",
                )
                tasks.append({"translation": record.name, "job_id": getattr(job, "id", None)})
            else:
                from offline_translation.tasks.translation_jobs import process_translation
                process_translation(record.name)
                tasks.append({"translation": record.name, "status": "completed"})
    return tasks


def _queue_name(priority: str | None) -> str:
    return {"Low": "long", "Normal": "default", "High": "short", "Critical": "short"}.get(
        priority or "Normal", "default"
    )
