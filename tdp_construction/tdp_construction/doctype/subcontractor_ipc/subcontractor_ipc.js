frappe.ui.form.on("Subcontractor IPC", {
	refresh(frm) {
		if (frm.doc.docstatus === 1 && !frm.doc.purchase_invoice) {
			frm.add_custom_button(__("Create Purchase Invoice"), () => {
				frappe.call({
					method: "tdp_construction.tdp_construction.doctype.subcontractor_ipc.subcontractor_ipc.create_purchase_invoice",
					args: { ipc_name: frm.doc.name },
					callback(r) {
						if (r.message) {
							frm.reload_doc();
							frappe.set_route("Form", "Purchase Invoice", r.message);
						}
					},
				});
			}, __("Create"));
		}
	},
});
