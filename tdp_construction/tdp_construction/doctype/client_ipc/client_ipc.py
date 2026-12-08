# Copyright (c) 2026, TDP and contributors
# For license information, please see license.txt

import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import flt

from tdp_construction.tdp_construction.utils import (
	calculate_ipc_totals,
	get_construction_settings,
	sync_source_billing,
	validate_ipc_quantities,
)


class ClientIPC(Document):
	def validate(self):
		calculate_ipc_totals(self, extra_deduction_field="other_deductions")
		validate_ipc_quantities(self, "boq_qty")

	def on_submit(self):
		sync_source_billing("BOQ", self.boq, self.items, "qty", sign=1)

	def on_cancel(self):
		sync_source_billing("BOQ", self.boq, self.items, "qty", sign=-1)


@frappe.whitelist()
def create_sales_invoice(ipc_name):
	"""Generate an ERPNext Sales Invoice from a submitted Client IPC including 15% KSA VAT."""
	ipc = frappe.get_doc("Client IPC", ipc_name)
	if ipc.docstatus != 1:
		frappe.throw(_("Please submit the Client IPC before creating a Sales Invoice."))
	if ipc.sales_invoice:
		frappe.throw(_("Sales Invoice {0} is already linked.").format(ipc.sales_invoice))

	settings = get_construction_settings()
	si = frappe.new_doc("Sales Invoice")
	si.company = ipc.company
	si.customer = ipc.customer
	si.project = ipc.project
	si.posting_date = ipc.posting_date
	si.remarks = _("Client IPC #{0} ({1}) for Project {2}").format(ipc.ipc_no or ipc.name, ipc.name, ipc.project)

	income_acc = settings.default_income_account or frappe.get_cached_value("Company", ipc.company, "default_income_account")
	si.append("items", {
		"item_name": _("Progress Billing - IPC #{0}").format(ipc.ipc_no or ipc.name),
		"description": _("Gross: {0} | Retention ({1}%): -{2} | Adv Recovery ({3}%): -{4} | Other: -{5}").format(
			flt(ipc.gross_current_amount, 2),
			flt(ipc.retention_pct, 2),
			flt(ipc.retention_amount, 2),
			flt(ipc.advance_recovery_pct, 2),
			flt(ipc.advance_recovery_amount, 2),
			flt(ipc.other_deductions, 2),
		),
		"qty": 1,
		"rate": flt(ipc.net_before_vat),
		"income_account": income_acc,
	})

	vat_acc = settings.default_vat_account
	if vat_acc and flt(ipc.vat_pct) > 0:
		si.append("taxes", {
			"charge_type": "On Net Total",
			"account_head": vat_acc,
			"rate": flt(ipc.vat_pct),
			"description": _("KSA VAT ({0}%)").format(flt(ipc.vat_pct)),
		})

	si.insert(ignore_permissions=True)
	ipc.db_set("sales_invoice", si.name)
	return si.name
