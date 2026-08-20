from __future__ import annotations


def retry_eligible_jobs():
    import frappe
    settings = frappe.get_cached_doc("Translation Settings")
    if not settings.enable_automatic_retries:
        return
    records = frappe.get_all(
        "Document Translation",
        filters={"translation_status": "Failed", "retry_count": ("<", settings.max_retries or 3)},
        pluck="name",
        limit=100,
    )
    for name in records:
        frappe.enqueue(
            "offline_translation.tasks.translation_jobs.process_translation",
            queue="long", translation_name=name, job_id=f"offline-translation-retry-{name}",
        )


def mark_changed_translations_outdated():
    import frappe

    from offline_translation.core.content_hash import content_hash
    rows = frappe.get_all(
        "Document Translation",
        filters={"translation_status": ("in", ["Completed", "Approved", "Needs Review"])},
        fields=["name", "reference_doctype", "reference_name", "reference_fieldname", "source_content_hash"],
        limit=1000,
    )
    for row in rows:
        value = frappe.db.get_value(row.reference_doctype, row.reference_name, row.reference_fieldname)
        if content_hash(value) != row.source_content_hash:
            frappe.db.set_value("Document Translation", row.name, "translation_status", "Outdated")
