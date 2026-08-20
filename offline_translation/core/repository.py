from __future__ import annotations

from offline_translation.core.content_hash import content_hash

ACTIVE_STATUSES = ("Pending", "Processing", "Completed", "Needs Review", "Approved", "Outdated", "Failed")


class TranslationRepository:
    def find(self, reference_doctype, reference_name, fieldname, target_language, child_name=None):
        import frappe
        filters = {
            "reference_doctype": reference_doctype,
            "reference_name": reference_name,
            "reference_fieldname": fieldname,
            "target_language": target_language,
            "child_name": child_name or "",
            "translation_status": ("in", ACTIVE_STATUSES),
        }
        names = frappe.get_all("Document Translation", filters=filters, pluck="name", limit=1)
        return frappe.get_doc("Document Translation", names[0]) if names else None

    def upsert_pending(
        self, *, reference_doctype, reference_name, fieldname, source_content,
        source_language, target_language, child_doctype=None, child_name=None, requested_by=None
    ):
        import frappe
        record = self.find(reference_doctype, reference_name, fieldname, target_language, child_name)
        if not record:
            record = frappe.new_doc("Document Translation")
            record.update({
                "reference_doctype": reference_doctype,
                "reference_name": reference_name,
                "reference_fieldname": fieldname,
                "child_doctype": child_doctype,
                "child_name": child_name,
                "target_language": target_language,
            })
        new_hash = content_hash(source_content)
        record.flags.source_changed = bool(
            record.get("source_content_hash") and record.get("source_content_hash") != new_hash
        )
        if record.get("translated_content") and record.flags.source_changed:
            record.translation_status = "Outdated"
        else:
            record.translation_status = "Pending"
        record.update({
            "source_language": source_language,
            "source_content": source_content,
            "source_content_hash": new_hash,
            "requested_by": requested_by or frappe.session.user,
            "error_message": None,
        })
        record.save(ignore_permissions=True)
        return record

    def complete(self, record, result, *, needs_review=False):
        import frappe
        record.flags.ignore_manual_edit = True
        record.update({
            "translated_content": result.translated_content,
            "translation_status": "Needs Review" if needs_review else "Completed",
            "source_language": result.source_language,
            "translation_provider": result.provider,
            "translation_model": result.model,
            "translation_route": " -> ".join(result.route),
            "translated_on": frappe.utils.now(),
            "duration_ms": result.duration_ms,
            "error_message": None,
        })
        record.save(ignore_permissions=True)
        return record

    def fail(self, record, error):
        record.translation_status = "Failed"
        record.error_message = str(error)[:2000]
        record.save(ignore_permissions=True)
