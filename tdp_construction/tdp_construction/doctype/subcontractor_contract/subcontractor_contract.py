# Copyright (c) 2026, TDP and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from frappe.utils import flt
from tdp_construction.tdp_construction.doctype.wbs.wbs import refresh_wbs_totals


class SubcontractorContract(Document):
	def validate(self):
		total = 0.0
		for row in self.items:
			row.amount = flt(row.contract_qty) * flt(row.rate)
			total += flt(row.amount)
		self.total_contract_value = total

	def on_submit(self):
		self.db_set("status", "Active")
		wbs_list = [r.wbs for r in self.items if r.wbs] + ([self.wbs] if self.wbs else [])
		if wbs_list:
			refresh_wbs_totals(wbs_list)

	def on_cancel(self):
		self.db_set("status", "Terminated")
		wbs_list = [r.wbs for r in self.items if r.wbs] + ([self.wbs] if self.wbs else [])
		if wbs_list:
			refresh_wbs_totals(wbs_list)


@frappe.whitelist()
def make_subcontractor_ipc(contract_name):
	"""Create an unsaved Subcontractor IPC pre-populated with remaining contract quantities."""
	sc = frappe.get_doc("Subcontractor Contract", contract_name)
	settings = frappe.get_single("TDP Construction Settings")
	ipc = frappe.new_doc("Subcontractor IPC")
	ipc.company = sc.company
	ipc.project = sc.project
	ipc.subcontractor_contract = sc.name
	ipc.supplier = sc.supplier
	ipc.retention_pct = flt(sc.retention_pct if sc.retention_pct is not None else (settings.default_retention_pct or 10))
	ipc.advance_recovery_pct = flt(settings.default_advance_recovery_pct or 0)
	ipc.vat_pct = flt(settings.default_vat_pct or 15)

	for row in sc.items:
		remaining = flt(row.contract_qty) - flt(row.billed_qty)
		if remaining <= 0:
			continue
		ipc.append("items", {
			"source_row": row.name,
			"item_name": row.item_name,
			"description": row.description,
			"uom": row.uom,
			"contract_qty": flt(row.contract_qty),
			"previous_qty": flt(row.billed_qty),
			"current_qty": remaining,
			"rate": flt(row.rate),
		})
	return ipc
