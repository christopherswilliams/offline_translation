(() => {
  const METHOD = "offline_translation.api.translation";

  async function add_translation_actions(frm) {
    if (!frm || frm.is_new() || frm.__offline_translation_actions_added) return;
    const response = await frappe.call({
      method: `${METHOD}.get_doctype_translation_options`,
      args: { doctype: frm.doctype },
      freeze: false,
    });
    const options = response.message;
    if (!options || !options.enabled) return;
    frm.__offline_translation_actions_added = true;

    frm.add_custom_button(__("Translate Document"), () => show_translate_dialog(frm, options), __("Translation"));
    frm.add_custom_button(__("View Translations"), () => {
      frappe.set_route("List", "Document Translation", {
        reference_doctype: frm.doctype,
        reference_name: frm.docname,
      });
    }, __("Translation"));
  }

  function show_translate_dialog(frm, options) {
    const languageOptions = options.target_languages.map((language) => ({ label: language, value: language }));
    const fieldOptions = options.fields.map((field) => ({ label: field.label || field.fieldname, value: field.fieldname }));
    const dialog = new frappe.ui.Dialog({
      title: __("Translate Document"),
      fields: [
        { fieldname: "target_languages", label: __("Target Languages"), fieldtype: "MultiSelectList", reqd: 1,
          get_data: (text) => languageOptions.filter((item) => !text || item.label.toLowerCase().includes(text.toLowerCase())) },
        { fieldname: "fields", label: __("Fields"), fieldtype: "MultiSelectList",
          get_data: (text) => fieldOptions.filter((item) => !text || item.label.toLowerCase().includes(text.toLowerCase())) },
      ],
      primary_action_label: __("Queue Translation"),
      primary_action(values) {
        frappe.call({
          method: `${METHOD}.translate_document`,
          args: {
            doctype: frm.doctype,
            name: frm.docname,
            target_languages: JSON.stringify(values.target_languages),
            fields: values.fields?.length ? JSON.stringify(values.fields) : null,
            background: 1,
          },
          freeze: true,
          freeze_message: __("Queueing translations…"),
        }).then((result) => {
          dialog.hide();
          frappe.show_alert({ message: __("{0} translation task(s) queued", [result.message.tasks.length]), indicator: "green" });
        });
      },
    });
    dialog.show();
  }

  // app_include_js is global; route changes are the least invasive generic DocType integration.
  frappe.router.on("change", () => setTimeout(() => add_translation_actions(window.cur_frm), 250));
  $(document).on("form-refresh", () => add_translation_actions(window.cur_frm));
})();
