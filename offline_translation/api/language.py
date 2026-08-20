import frappe

from offline_translation.providers.registry import get_provider


@frappe.whitelist()
def get_available_languages():
    settings = frappe.get_cached_doc("Translation Settings")
    provider = get_provider(settings.default_provider or "argos")
    return sorted(provider.get_supported_languages())


@frappe.whitelist()
def get_supported_language_pairs():
    settings = frappe.get_cached_doc("Translation Settings")
    provider = get_provider(settings.default_provider or "argos")
    return [{"source": source, "target": target} for source, target in sorted(provider.get_supported_pairs())]
