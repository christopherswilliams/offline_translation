from __future__ import annotations


def translation_query_conditions(user=None):
    """Do not pre-authorize records; document-level checks remain mandatory."""
    import frappe
    user = user or frappe.session.user
    if user == "Administrator" or {"Translation Manager", "Translation Administrator"} & set(
        frappe.get_roles(user)
    ):
        return ""
    # SQL query conditions cannot safely reproduce every dynamic permission rule.
    # Restrict listing to records requested by the user; has_permission does the definitive check.
    return f"`tabDocument Translation`.`requested_by` = {frappe.db.escape(user)}"


def has_translation_permission(doc, user=None, permission_type=None):
    import frappe
    user = user or frappe.session.user
    if user == "Administrator":
        return True
    if not frappe.has_permission(doc.reference_doctype, ptype="read", doc=doc.reference_name, user=user):
        return False
    if permission_type in {"write", "create", "delete", "submit", "cancel"}:
        roles = set(frappe.get_roles(user))
        required = {
            "write": {"Translation Editor", "Translation Reviewer", "Translation Manager"},
            "create": {"Translation User", "Translation Editor", "Translation Manager"},
            "delete": {"Translation Manager"},
        }.get(permission_type, {"Translation Manager"})
        return bool(roles & required)
    return True
