# Copyright (c) 2026, TDP and contributors
# For license information, please see license.txt

import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import flt

from tdp_construction.tdp_construction.doctype.wbs.wbs import refresh_wbs_totals


class BOQWBSAllocation(Document):
	def validate(self):
		if self.boq and frappe.db.exists("BOQ", self.boq):
			boq = frappe.get_doc("BOQ", self.boq)
			row = next(
				(r for r in boq.items if (self.boq_item_ref and r.name == self.boq_item_ref) or r.item_name == self.boq_item_name),
				None,
			)
			if row:
				self.boq_item_ref = row.name
				self.boq_qty = flt(row.qty)
				self.boq_budget_amount = flt(row.budget_amount) or flt(row.cost_amount)
				self.boq_selling_amount = flt(row.selling_amount)

		boq_qty = flt(self.boq_qty)
		boq_budget = flt(self.boq_budget_amount)
		boq_selling = flt(self.boq_selling_amount)

		total_pct = 0.0
		total_qty = 0.0
		for row in self.allocations or []:
			if flt(row.allocation_pct) > 0 and flt(row.allocated_qty) == 0 and boq_qty > 0:
				row.allocated_qty = boq_qty * flt(row.allocation_pct) / 100.0
			elif flt(row.allocated_qty) > 0 and flt(row.allocation_pct) == 0 and boq_qty > 0:
				row.allocation_pct = flt(row.allocated_qty) / boq_qty * 100.0

			ratio = flt(row.allocation_pct) / 100.0
			row.allocated_cost_budget = boq_budget * ratio
			row.allocated_selling_value = boq_selling * ratio
			total_pct += flt(row.allocation_pct)
			total_qty += flt(row.allocated_qty)

		self.total_allocated_pct = total_pct
		self.total_allocated_qty = total_qty

		if total_pct > 100.01:
			frappe.throw(_("Total Allocation % ({0}%) cannot exceed 100%.").format(flt(total_pct, 2)))

	def on_submit(self):
		if abs(flt(self.total_allocated_pct) - 100.0) > 0.1:
			frappe.throw(_("Total Allocation % must equal 100% before submitting (currently {0}%).").format(flt(self.total_allocated_pct, 2)))
		refresh_wbs_totals([r.wbs for r in self.allocations if r.wbs])

	def on_cancel(self):
		refresh_wbs_totals([r.wbs for r in self.allocations if r.wbs])
