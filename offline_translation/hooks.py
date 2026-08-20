app_name = "offline_translation"
app_title = "Offline Translation"
app_publisher = "Offline Translation Contributors"
app_description = "Offline, generic document-content translation for Frappe"
app_email = "maintainers@example.invalid"
app_license = "MIT"
required_apps = []

app_include_js = ["/assets/offline_translation/js/offline_translation.js"]

doc_events = {
    "*": {
        "on_update": "offline_translation.tasks.events.on_document_update",
        "on_submit": "offline_translation.tasks.events.on_document_submit",
    }
}

scheduler_events = {
    "hourly": ["offline_translation.tasks.maintenance.retry_eligible_jobs"],
    "daily": ["offline_translation.tasks.maintenance.mark_changed_translations_outdated"],
}

after_install = "offline_translation.setup.install.after_install"

fixtures = [{"dt": "Role", "filters": [["role_name", "in", [
    "Translation User", "Translation Editor", "Translation Reviewer",
    "Translation Manager", "Translation Administrator",
]]]}]

permission_query_conditions = {
    "Document Translation": "offline_translation.core.permissions.translation_query_conditions",
}
has_permission = {
    "Document Translation": "offline_translation.core.permissions.has_translation_permission",
}
