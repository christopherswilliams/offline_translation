ROLES = (
    "Translation User", "Translation Editor", "Translation Reviewer",
    "Translation Manager", "Translation Administrator",
)


def after_install():
    import frappe
    for role_name in ROLES:
        if not frappe.db.exists("Role", role_name):
            frappe.get_doc({"doctype": "Role", "role_name": role_name}).insert(ignore_permissions=True)
    settings = frappe.get_single("Translation Settings")
    if not settings.default_provider:
        settings.default_provider = "argos"
        settings.offline_only = 1
        settings.save(ignore_permissions=True)
