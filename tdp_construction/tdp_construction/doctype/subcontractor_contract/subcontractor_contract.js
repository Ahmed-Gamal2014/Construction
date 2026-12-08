frappe.ui.form.on("Subcontractor Contract", {
	refresh(frm) {
		if (frm.doc.docstatus === 1 && frm.doc.status !== "Completed") {
			frm.add_custom_button(__("Create Subcontractor IPC"), () => {
				frappe.call({
					method: "tdp_construction.tdp_construction.doctype.subcontractor_contract.subcontractor_contract.make_subcontractor_ipc",
					args: { contract_name: frm.doc.name },
					callback(r) {
						if (r.message) {
							frappe.model.sync(r.message);
							frappe.set_route("Form", r.message.doctype, r.message.name);
						}
					},
				});
			}, __("Create"));
		}
	},
});
