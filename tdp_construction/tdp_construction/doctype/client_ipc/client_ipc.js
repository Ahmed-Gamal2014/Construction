frappe.ui.form.on("Client IPC", {
	refresh(frm) {
		if (frm.doc.docstatus === 1 && !frm.doc.sales_invoice) {
			frm.add_custom_button(__("Create Sales Invoice"), () => {
				frappe.call({
					method: "tdp_construction.tdp_construction.doctype.client_ipc.client_ipc.create_sales_invoice",
					args: { ipc_name: frm.doc.name },
					callback(r) {
						if (r.message) {
							frm.reload_doc();
							frappe.set_route("Form", "Sales Invoice", r.message);
						}
					},
				});
			}, __("Create"));
		}
	},
});
