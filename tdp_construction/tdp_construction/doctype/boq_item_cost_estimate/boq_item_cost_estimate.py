# Copyright (c) 2026, TDP and contributors
# For license information, please see license.txt

import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import flt

from tdp_construction.tdp_construction.doctype.wbs.wbs import refresh_wbs_totals


class BOQItemCostEstimate(Document):
	def validate(self):
		boq_qty = flt(self.boq_qty) or 1.0
		cat_totals = {"Material": 0.0, "Labor": 0.0, "Equipment": 0.0, "Subcontract": 0.0, "Overhead": 0.0}
		direct_total = 0.0

		for row in self.cost_lines or []:
			waste_mult = 1.0 + flt(row.wastage_pct) / 100.0
			base = flt(row.qty_per_unit) * flt(row.unit_cost) * waste_mult
			if row.basis == "Lump Sum / Total":
				row.total_cost = base
				row.effective_unit_cost = base / boq_qty
			else:
				row.effective_unit_cost = base
				row.total_cost = base * boq_qty

			cat = row.cost_category or "Material"
			cat_totals[cat] = cat_totals.get(cat, 0.0) + flt(row.total_cost)
			direct_total += flt(row.total_cost)

		self.material_cost = cat_totals["Material"]
		self.labor_cost = cat_totals["Labor"]
		self.equipment_cost = cat_totals["Equipment"]
		self.subcontract_cost = cat_totals["Subcontract"]
		self.overhead_cost = cat_totals["Overhead"]
		self.direct_cost_total = direct_total

		self.indirect_overhead_amount = direct_total * flt(self.indirect_overhead_pct) / 100.0
		self.contingency_amount = direct_total * flt(self.contingency_pct) / 100.0
		self.total_estimated_cost = direct_total + flt(self.indirect_overhead_amount) + flt(self.contingency_amount)
		self.estimated_unit_cost = self.total_estimated_cost / boq_qty
		self.budget_amount = self.total_estimated_cost
		self.suggested_selling_rate = self.estimated_unit_cost * (1.0 + flt(self.markup_pct) / 100.0)

	def on_submit(self):
		self._sync_to_boq(apply=True)

	def on_cancel(self):
		self._sync_to_boq(apply=False)

	def _sync_to_boq(self, apply=True):
		if not self.boq or not frappe.db.exists("BOQ", self.boq):
			return
		boq = frappe.get_doc("BOQ", self.boq)
		target = None
		for row in boq.items:
			if self.boq_item_ref and row.name == self.boq_item_ref:
				target = row
				break
			if row.item_name == self.boq_item_name:
				target = row
				break

		if not target:
			return

		if apply:
			target.cost_rate = flt(self.estimated_unit_cost)
			target.cost_amount = flt(target.qty) * flt(target.cost_rate)
			target.budget_amount = flt(self.budget_amount)
			target.cost_estimate = self.name
			if self.wbs:
				target.wbs = self.wbs
			if self.csi_code:
				target.csi_code = self.csi_code
		else:
			if target.cost_estimate == self.name:
				target.cost_estimate = None

		boq.flags.ignore_validate_update_after_submit = True
		boq.validate()
		boq.save(ignore_permissions=True)
		if self.wbs:
			refresh_wbs_totals([self.wbs])
