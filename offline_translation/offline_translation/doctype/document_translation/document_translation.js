frappe.ui.form.on("Document Translation", {
  refresh(frm) {
    const canReview = ["Translation Reviewer", "Translation Manager"].some((role) => frappe.user.has_role(role));
    if (["Completed", "Needs Review", "Manually Edited"].includes(frm.doc.translation_status)
        && canReview) {
      frm.add_custom_button(__("Approve"), () => {
        frappe.call({
          method: "offline_translation.api.translation.approve_translation",
          args: { name: frm.doc.name },
          freeze: true,
        }).then(() => frm.reload_doc());
      });
    }
    if (["Failed", "Outdated", "Rejected"].includes(frm.doc.translation_status)) {
      frm.add_custom_button(__("Retranslate"), () => {
        frappe.call({
          method: "offline_translation.api.translation.retranslate",
          args: { name: frm.doc.name, background: 1 },
        }).then(() => frappe.show_alert(__("Translation queued")));
      });
    }
  },
});
