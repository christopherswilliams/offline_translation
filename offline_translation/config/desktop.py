from frappe import _


def get_data():
    return [{
        "module_name": "Offline Translation",
        "type": "module",
        "label": _("Offline Translation"),
        "color": "blue",
        "icon": "octicon octicon-globe",
        "description": _("Manage private, offline document translations"),
    }]
