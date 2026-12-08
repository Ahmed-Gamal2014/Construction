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


class SubcontractorIPC(Document):
	def validate(self):
		calculate_ipc_totals(self, extra_deduction_field="back_charges")
		validate_ipc_quantities(self, "contract_qty")

	def on_submit(self):
		sync_source_billing("Subcontractor Contract", self.subcontractor_contract, self.items, "contract_qty", sign=1)

	def on_cancel(self):
		sync_source_billing("Subcontractor Contract", self.subcontractor_contract, self.items, "contract_qty", sign=-1)


@frappe.whitelist()
def create_purchase_invoice(ipc_name):
	"""Generate an ERPNext Purchase Invoice from a submitted Subcontractor IPC including 15% KSA VAT."""
	ipc = frappe.get_doc("Subcontractor IPC", ipc_name)
	if ipc.docstatus != 1:
		frappe.throw(_("Please submit the Subcontractor IPC before creating a Purchase Invoice."))
	if ipc.purchase_invoice:
		frappe.throw(_("Purchase Invoice {0} is already linked.").format(ipc.purchase_invoice))

	settings = get_construction_settings()
	pi = frappe.new_doc("Purchase Invoice")
	pi.company = ipc.company
	pi.supplier = ipc.supplier
	pi.project = ipc.project
	pi.posting_date = ipc.posting_date
	pi.remarks = _("Subcontractor IPC {0} for Project {1}").format(ipc.name, ipc.project)

	exp_acc = settings.default_expense_account or frappe.get_cached_value("Company", ipc.company, "default_expense_account")
	pi.append("items", {
		"item_name": _("Subcontractor Progress - {0}").format(ipc.name),
		"description": _("Gross: {0} | Retention ({1}%): -{2} | Adv Recovery ({3}%): -{4} | Back Charges: -{5}").format(
			flt(ipc.gross_current_amount, 2),
			flt(ipc.retention_pct, 2),
			flt(ipc.retention_amount, 2),
			flt(ipc.advance_recovery_pct, 2),
			flt(ipc.advance_recovery_amount, 2),
			flt(ipc.back_charges, 2),
		),
		"qty": 1,
		"rate": flt(ipc.net_before_vat),
		"expense_account": exp_acc,
	})

	vat_acc = settings.default_vat_account
	if vat_acc and flt(ipc.vat_pct) > 0:
		pi.append("taxes", {
			"charge_type": "On Net Total",
			"account_head": vat_acc,
			"rate": flt(ipc.vat_pct),
			"description": _("KSA VAT ({0}%)").format(flt(ipc.vat_pct)),
		})

	pi.insert(ignore_permissions=True)
	ipc.db_set("purchase_invoice", pi.name)
	return pi.name
