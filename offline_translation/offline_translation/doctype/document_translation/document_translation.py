import hashlib

import frappe
from frappe.model.document import Document

from offline_translation.core.content_hash import content_hash


class DocumentTranslation(Document):
    def autoname(self):
        identity = "\0".join([
            self.reference_doctype or "", self.reference_name or "", self.child_name or "",
            self.reference_fieldname or "", self.target_language or "",
        ])
        self.name = "TR-" + hashlib.sha256(identity.encode()).hexdigest()[:24]

    def validate(self):
        if self.source_language and self.source_language == self.target_language:
            frappe.throw("Source and target languages must differ")
        if self.source_content_hash != content_hash(self.source_content):
            frappe.throw("Source content hash does not match source content")
        meta = frappe.get_meta(self.child_doctype or self.reference_doctype)
        if not meta.get_field(self.reference_fieldname):
            frappe.throw(f"Field {self.reference_fieldname} does not exist")

    def before_save(self):
        if self.is_new() or not self.has_value_changed("translated_content"):
            return
        if self.translation_status in {"Completed", "Needs Review", "Approved"} and not self.flags.ignore_manual_edit:
            self.translation_status = "Manually Edited"
            self.last_manually_edited_by = frappe.session.user
            self.last_manually_edited_on = frappe.utils.now()
