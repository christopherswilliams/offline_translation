import frappe
from frappe.model.document import Document


class TranslationSettings(Document):
    def validate(self):
        if self.offline_only and self.default_provider not in {"argos"}:
            frappe.throw("Offline-only mode requires a local provider")
        if (self.max_retries or 0) < 0:
            frappe.throw("Maximum retries cannot be negative")
        languages = [row.language for row in self.target_languages if row.enabled]
        if len(languages) != len(set(languages)):
            frappe.throw("Default target languages must be unique")
