frappe.ui.form.on("BOQ", {
	refresh(frm) {
		if (frm.doc.docstatus === 1 && frm.doc.status !== "Completed") {
			frm.add_custom_button(__("Create Client IPC"), () => {
				frappe.call({
					method: "tdp_construction.tdp_construction.doctype.boq.boq.make_client_ipc",
					args: { boq_name: frm.doc.name },
					callback(r) {
						if (r.message) {
							frappe.model.sync(r.message);
							frappe.set_route("Form", r.message.doctype, r.message.name);
						}
					},
				});
			}, __("Create"));
			frm.add_custom_button(__("Allocate Item to WBS"), () => {
				const opts = frm.doc.items.map((r) => ({ label: `${r.idx}. ${r.item_name}`, value: r.name }));
				frappe.prompt(
					[{ fieldname: "row_name", label: __("BOQ Item"), fieldtype: "Select", options: opts, reqd: 1 }],
					(vals) => {
						frappe.call({
							method: "tdp_construction.tdp_construction.doctype.boq.boq.make_wbs_allocation",
							args: { boq_name: frm.doc.name, item_row_name: vals.row_name },
							callback(r) {
								if (r.message) {
									frappe.model.sync(r.message);
									frappe.set_route("Form", r.message.doctype, r.message.name);
								}
							},
						});
					},
					__("Split BOQ Item across WBS"),
					__("Create Allocation")
				);
			}, __("Create"));
		}
		if (!frm.is_new() && frm.doc.items && frm.doc.items.length) {
			frm.add_custom_button(__("Estimate Item Cost"), () => {
				const opts = frm.doc.items.map((r) => ({ label: `${r.idx}. ${r.item_name}`, value: r.name }));
				frappe.prompt(
					[{ fieldname: "row_name", label: __("BOQ Item"), fieldtype: "Select", options: opts, reqd: 1 }],
					(vals) => {
						frappe.call({
							method: "tdp_construction.tdp_construction.doctype.boq.boq.make_item_cost_estimate",
							args: { boq_name: frm.doc.name, item_row_name: vals.row_name },
							callback(r) {
								if (r.message) {
									frappe.model.sync(r.message);
									frappe.set_route("Form", r.message.doctype, r.message.name);
								}
							},
						});
					},
					__("Select BOQ Item to Estimate"),
					__("Create Estimate")
				);
			}, __("Create"));
			frm.add_custom_button(__("Allocate Item to WBS"), () => {
				const opts = frm.doc.items.map((r) => ({ label: `${r.idx}. ${r.item_name}`, value: r.name }));
				frappe.prompt(
					[{ fieldname: "row_name", label: __("BOQ Item"), fieldtype: "Select", options: opts, reqd: 1 }],
					(vals) => {
						frappe.call({
							method: "tdp_construction.tdp_construction.doctype.boq.boq.make_wbs_allocation",
							args: { boq_name: frm.doc.name, item_row_name: vals.row_name },
							callback(r) {
								if (r.message) {
									frappe.model.sync(r.message);
									frappe.set_route("Form", r.message.doctype, r.message.name);
								}
							},
						});
					},
					__("Split BOQ Item across WBS"),
					__("Create Allocation")
				);
			}, __("Create"));
		}
	},
});
