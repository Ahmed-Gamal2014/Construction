# Copyright (c) 2026, TDP and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from frappe.utils import flt

from tdp_construction.tdp_construction.doctype.wbs.wbs import refresh_wbs_totals


class BOQ(Document):
	def validate(self):
		total_cost = 0.0
		total_selling = 0.0
		total_budget = 0.0
		total_actual = 0.0
		for row in self.items:
			row.cost_amount = flt(row.qty) * flt(row.cost_rate)
			row.selling_amount = flt(row.qty) * flt(row.selling_rate)
			if not flt(row.budget_amount) and flt(row.cost_amount) > 0:
				row.budget_amount = flt(row.cost_amount)
			row.budget_variance = flt(row.budget_amount) - flt(row.actual_cost)
			total_cost += flt(row.cost_amount)
			total_selling += flt(row.selling_amount)
			total_budget += flt(row.budget_amount)
			total_actual += flt(row.actual_cost)
		self.total_cost_amount = total_cost
		self.total_selling_amount = total_selling
		self.estimated_margin = total_selling - total_cost
		self.margin_pct = (self.estimated_margin / total_selling * 100.0) if total_selling else 0.0
		self.total_budget_amount = total_budget
		self.total_actual_cost = total_actual
		self.budget_variance = total_budget - total_actual

	def on_submit(self):
		self.db_set("status", "Approved")
		refresh_wbs_totals([r.wbs for r in self.items if r.wbs])

	def on_cancel(self):
		self.db_set("status", "Cancelled")
		refresh_wbs_totals([r.wbs for r in self.items if r.wbs])


@frappe.whitelist()
def make_client_ipc(boq_name):
	"""Create a new unsaved Client IPC pre-populated with remaining BOQ quantities."""
	boq = frappe.get_doc("BOQ", boq_name)
	settings = frappe.get_single("TDP Construction Settings")
	ipc = frappe.new_doc("Client IPC")
	ipc.company = boq.company
	ipc.project = boq.project
	ipc.boq = boq.name
	ipc.customer = boq.customer
	ipc.retention_pct = flt(settings.default_retention_pct or 10)
	ipc.advance_recovery_pct = flt(settings.default_advance_recovery_pct or 0)
	ipc.vat_pct = flt(settings.default_vat_pct or 15)

	last_no = frappe.db.count("Client IPC", {"project": boq.project, "docstatus": ["!=", 2]})
	ipc.ipc_no = last_no + 1

	for row in boq.items:
		remaining = flt(row.qty) - flt(row.billed_qty)
		if remaining <= 0:
			continue
		ipc.append("items", {
			"source_row": row.name,
			"item_name": row.item_name,
			"description": row.description,
			"uom": row.uom,
			"boq_qty": flt(row.qty),
			"previous_qty": flt(row.billed_qty),
			"current_qty": remaining,
			"rate": flt(row.selling_rate),
		})
	return ipc


@frappe.whitelist()
def make_item_cost_estimate(boq_name, item_row_name):
	"""Create an unsaved BOQ Item Cost Estimate for a specific BOQ Item row."""
	boq = frappe.get_doc("BOQ", boq_name)
	row = next((r for r in boq.items if r.name == item_row_name), None)
	if not row:
		frappe.throw("BOQ Item row not found.")
	est = frappe.new_doc("BOQ Item Cost Estimate")
	est.project = boq.project
	est.boq = boq.name
	est.boq_item_ref = row.name
	est.boq_item_name = row.item_name
	est.wbs = row.wbs
	est.csi_code = row.csi_code
	est.uom = row.uom
	est.boq_qty = flt(row.qty) or 1.0
	return est


@frappe.whitelist()
def make_wbs_allocation(boq_name, item_row_name):
	"""Create an unsaved BOQ WBS Allocation to split a BOQ Item across multiple WBS & CSI Codes."""
	boq = frappe.get_doc("BOQ", boq_name)
	row = next((r for r in boq.items if r.name == item_row_name), None)
	if not row:
		frappe.throw("BOQ Item row not found.")
	alloc = frappe.new_doc("BOQ WBS Allocation")
	alloc.project = boq.project
	alloc.boq = boq.name
	alloc.boq_item_ref = row.name
	alloc.boq_item_name = row.item_name
	alloc.boq_qty = flt(row.qty)
	alloc.boq_budget_amount = flt(row.budget_amount) or flt(row.cost_amount)
	alloc.boq_selling_amount = flt(row.selling_amount)
	return alloc
