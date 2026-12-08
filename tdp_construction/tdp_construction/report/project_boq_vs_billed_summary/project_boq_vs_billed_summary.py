# Copyright (c) 2026, TDP and contributors
# For license information, please see license.txt

import frappe
from frappe import _
from frappe.utils import flt


def execute(filters=None):
	filters = filters or {}
	columns = [
		{"fieldname": "name", "label": _("BOQ"), "fieldtype": "Link", "options": "BOQ", "width": 150},
		{"fieldname": "title", "label": _("Title"), "fieldtype": "Data", "width": 180},
		{"fieldname": "project", "label": _("Project"), "fieldtype": "Link", "options": "Project", "width": 150},
		{"fieldname": "customer", "label": _("Client"), "fieldtype": "Link", "options": "Customer", "width": 150},
		{"fieldname": "status", "label": _("Status"), "fieldtype": "Data", "width": 110},
		{"fieldname": "total_cost_amount", "label": _("Est. Cost"), "fieldtype": "Currency", "width": 130},
		{"fieldname": "total_selling_amount", "label": _("Contract Value"), "fieldtype": "Currency", "width": 140},
		{"fieldname": "estimated_margin", "label": _("Est. Margin"), "fieldtype": "Currency", "width": 130},
		{"fieldname": "total_billed_amount", "label": _("Billed Amount"), "fieldtype": "Currency", "width": 140},
		{"fieldname": "remaining_amount", "label": _("Remaining"), "fieldtype": "Currency", "width": 130},
		{"fieldname": "overall_progress_pct", "label": _("Progress %"), "fieldtype": "Percent", "width": 100},
	]
	cond = {"docstatus": ["!=", 2]}
	if filters.get("project"):
		cond["project"] = filters["project"]
	rows = frappe.get_all(
		"BOQ",
		filters=cond,
		fields=[
			"name", "title", "project", "customer", "status",
			"total_cost_amount", "total_selling_amount", "estimated_margin",
			"total_billed_amount", "overall_progress_pct",
		],
		order_by="modified desc",
	)
	for r in rows:
		r["remaining_amount"] = flt(r["total_selling_amount"]) - flt(r["total_billed_amount"])
	return columns, rows
