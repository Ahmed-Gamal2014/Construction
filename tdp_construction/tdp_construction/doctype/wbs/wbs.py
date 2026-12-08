# Copyright (c) 2026, TDP and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from frappe.utils import flt


class WBS(Document):
	def validate(self):
		line_budget = 0.0
		line_actual = 0.0
		for row in self.budget_lines or []:
			row.variance_amount = flt(row.budget_amount) - flt(row.actual_amount)
			line_budget += flt(row.budget_amount)
			line_actual += flt(row.actual_amount)

		if self.budget_lines:
			self.budget_amount = line_budget
			if line_actual > 0:
				self.actual_cost = line_actual

		# 1. Many-to-Many allocations from submitted BOQ WBS Allocation
		alloc_rows = frappe.db.sql(
			"""
			SELECT
				COALESCE(SUM(ai.allocated_cost_budget), 0) AS alloc_budget,
				COALESCE(SUM(ai.allocated_selling_value), 0) AS alloc_selling
			FROM `tabBOQ WBS Allocation Item` ai
			INNER JOIN `tabBOQ WBS Allocation` a ON a.name = ai.parent
			WHERE ai.wbs = %s AND a.docstatus = 1
			""",
			(self.name,),
			as_dict=True,
		)

		# 2. Direct BOQ Item.wbs fallback (exclude BOQ items that already have a submitted BOQ WBS Allocation)
		boq_rows = frappe.db.sql(
			"""
			SELECT
				COALESCE(SUM(bi.budget_amount), 0) AS budget_total,
				COALESCE(SUM(bi.selling_amount), 0) AS selling_total,
				COALESCE(SUM(bi.actual_cost), 0) AS boq_actual
			FROM `tabBOQ Item` bi
			INNER JOIN `tabBOQ` b ON b.name = bi.parent
			WHERE bi.wbs = %s AND b.docstatus = 1
			AND NOT EXISTS (
				SELECT 1 FROM `tabBOQ WBS Allocation` a
				WHERE a.boq = b.name AND a.boq_item_ref = bi.name AND a.docstatus = 1
			)
			""",
			(self.name,),
			as_dict=True,
		)

		self.boq_cost_budget = flt(alloc_rows[0].alloc_budget if alloc_rows else 0) + flt(boq_rows[0].budget_total if boq_rows else 0)
		self.boq_selling_value = flt(alloc_rows[0].alloc_selling if alloc_rows else 0) + flt(boq_rows[0].selling_total if boq_rows else 0)
		if not self.budget_lines and flt(self.budget_amount) == 0:
			self.budget_amount = self.boq_cost_budget

		# 3. Subcontract Item (line-level Many-to-Many) + header fallback
		sc_line_rows = frappe.db.sql(
			"""
			SELECT
				COALESCE(SUM(si.amount), 0) AS committed,
				COALESCE(SUM(si.billed_amount), 0) AS billed
			FROM `tabSubcontract Item` si
			INNER JOIN `tabSubcontractor Contract` sc ON sc.name = si.parent
			WHERE si.wbs = %s AND sc.docstatus = 1
			""",
			(self.name,),
			as_dict=True,
		)
		sc_hdr_rows = frappe.db.sql(
			"""
			SELECT
				COALESCE(SUM(sc.total_contract_value), 0) AS committed,
				COALESCE(SUM(sc.total_billed_amount), 0) AS billed
			FROM `tabSubcontractor Contract` sc
			WHERE sc.wbs = %s AND sc.docstatus = 1
			AND NOT EXISTS (
				SELECT 1 FROM `tabSubcontract Item` si
				WHERE si.parent = sc.name AND COALESCE(si.wbs, '') != ''
			)
			""",
			(self.name,),
			as_dict=True,
		)

		self.committed_cost = flt(sc_line_rows[0].committed if sc_line_rows else 0) + flt(sc_hdr_rows[0].committed if sc_hdr_rows else 0)
		sc_billed = flt(sc_line_rows[0].billed if sc_line_rows else 0) + flt(sc_hdr_rows[0].billed if sc_hdr_rows else 0)
		if not self.budget_lines and sc_billed > 0:
			self.actual_cost = sc_billed + flt(boq_rows[0].boq_actual if boq_rows else 0)

		self.budget_variance = flt(self.budget_amount) - flt(self.actual_cost)
		self.utilization_pct = (flt(self.actual_cost) / flt(self.budget_amount) * 100.0) if flt(self.budget_amount) else 0.0


def refresh_wbs_totals(wbs_names):
	"""Recompute and save WBS rollups for a set of WBS names."""
	for name in set(wbs_names or []):
		if name and frappe.db.exists("WBS", name):
			doc = frappe.get_doc("WBS", name)
			doc.save(ignore_permissions=True)
