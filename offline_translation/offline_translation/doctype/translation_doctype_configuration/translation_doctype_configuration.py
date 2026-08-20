import frappe
from frappe.model.document import Document

from offline_translation.core.configuration import SUPPORTED_FIELD_TYPES


class TranslationDocTypeConfiguration(Document):
    def validate(self):
        meta = frappe.get_meta(self.reference_doctype)
        if self.reference_doctype.startswith("Translation ") or self.reference_doctype == "Document Translation":
            frappe.throw("Translation application DocTypes cannot translate themselves")
        seen = set()
        for row in self.translatable_fields:
            if row.fieldname in seen:
                frappe.throw(f"Translatable field {row.fieldname} is duplicated")
            seen.add(row.fieldname)
            field = meta.get_field(row.fieldname)
            if not field:
                frappe.throw(f"Field {row.fieldname} no longer exists on {self.reference_doctype}")
            if field.fieldtype not in SUPPORTED_FIELD_TYPES:
                frappe.throw(f"Field {row.fieldname} has unsupported type {field.fieldtype}")
            row.field_type = field.fieldtype
        if self.source_language_mode == "Document Field":
            language_field = meta.get_field(self.source_language_field)
            if not language_field:
                frappe.throw(f"Language field {self.source_language_field} does not exist")
