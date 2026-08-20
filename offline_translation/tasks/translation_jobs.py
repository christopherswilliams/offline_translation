from __future__ import annotations

from offline_translation.core.content_hash import content_hash
from offline_translation.core.repository import TranslationRepository
from offline_translation.core.translation_manager import TranslationManager


def process_translation(translation_name: str):
    import frappe
    record = frappe.get_doc("Document Translation", translation_name)
    repository = TranslationRepository()
    job_log = _start_job(record)
    try:
        current_doc = frappe.get_doc(record.reference_doctype, record.reference_name)
        current_content = current_doc.get(record.reference_fieldname)
        if content_hash(current_content) != record.source_content_hash:
            record.translation_status = "Outdated"
            record.error_message = "Source content changed before translation started"
            record.save(ignore_permissions=True)
            _finish_job(job_log, "Cancelled", record.error_message)
            return

        config = _configuration(record.reference_doctype)
        field_config = next(
            (row for row in config.translatable_fields if row.fieldname == record.reference_fieldname), None
        )
        record.translation_status = "Processing"
        record.save(ignore_permissions=True)
        settings = frappe.get_cached_doc("Translation Settings")
        result = TranslationManager(settings.default_provider or "argos").translate_text(
            record.source_content,
            record.target_language,
            source_language=record.source_language or None,
            fieldtype=field_config.field_type if field_config else None,
            translate_html=bool(field_config and field_config.translate_html),
            allow_pivot=bool(settings.allow_pivot_translation),
            pivot_language=settings.pivot_language or "en",
        )
        repository.complete(record, result, needs_review=bool(field_config and field_config.require_review))
        _finish_job(job_log, "Completed")
    except Exception as exc:
        frappe.log_error(title=f"Offline translation failed: {translation_name}", message=frappe.get_traceback())
        repository.fail(record, exc)
        _finish_job(job_log, "Failed", str(exc))
        raise


def _configuration(reference_doctype):
    from offline_translation.core.configuration import get_doctype_configuration
    config = get_doctype_configuration(reference_doctype)
    if not config:
        raise RuntimeError(f"Translation configuration was disabled for {reference_doctype}")
    return config


def _start_job(record):
    import frappe
    job = frappe.new_doc("Translation Job")
    job.update({
        "document_translation": record.name,
        "status": "Processing",
        "started_on": frappe.utils.now(),
        "attempt": (record.get("retry_count") or 0) + 1,
    })
    job.insert(ignore_permissions=True)
    record.retry_count = job.attempt
    record.save(ignore_permissions=True)
    return job


def _finish_job(job, status, error=None):
    import frappe
    job.status = status
    job.completed_on = frappe.utils.now()
    job.error_message = (error or "")[:2000]
    if job.started_on:
        job.duration_seconds = frappe.utils.time_diff_in_seconds(job.completed_on, job.started_on)
    job.save(ignore_permissions=True)
