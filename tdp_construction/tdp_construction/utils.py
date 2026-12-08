# Copyright (c) 2026, TDP and contributors
# For license information, please see license.txt

import frappe
from frappe import _
from frappe.utils import flt


def get_construction_settings():
	"""Return TDP Construction Settings singleton."""
	return frappe.get_single("TDP Construction Settings")


def calculate_ipc_totals(doc, extra_deduction_field="other_deductions"):
	"""Compute gross, retention, advance recovery, net before VAT, 15% KSA VAT, and net payable."""
	gross = 0.0
	prev_total = 0.0
	cum_total = 0.0
	for row in doc.get("items") or []:
		row.cumulative_qty = flt(row.previous_qty) + flt(row.current_qty)
		row.previous_amount = flt(row.previous_qty) * flt(row.rate)
		row.current_amount = flt(row.current_qty) * flt(row.rate)
		row.cumulative_amount = flt(row.cumulative_qty) * flt(row.rate)
		limit_qty = flt(row.get("boq_qty") or row.get("contract_qty"))
		row.completion_pct = (flt(row.cumulative_qty) / limit_qty * 100.0) if limit_qty else 0.0
		gross += flt(row.current_amount)
		prev_total += flt(row.previous_amount)
		cum_total += flt(row.cumulative_amount)

	doc.gross_previous_amount = prev_total
	doc.gross_current_amount = gross
	doc.gross_cumulative_amount = cum_total
	doc.retention_amount = gross * flt(doc.retention_pct) / 100.0
	doc.advance_recovery_amount = gross * flt(doc.advance_recovery_pct) / 100.0
	extra = flt(doc.get(extra_deduction_field))
	doc.net_before_vat = gross - flt(doc.retention_amount) - flt(doc.advance_recovery_amount) - extra
	doc.vat_amount = flt(doc.net_before_vat) * flt(doc.vat_pct) / 100.0
	doc.net_payable_amount = flt(doc.net_before_vat) + flt(doc.vat_amount)


def validate_ipc_quantities(doc, max_qty_field):
	"""Ensure cumulative billed quantity does not exceed approved contract/BOQ quantity."""
	for row in doc.get("items") or []:
		if flt(row.current_qty) < 0:
			frappe.throw(_("Row {0}: Current Qty cannot be negative.").format(row.idx))
		limit = flt(row.get(max_qty_field))
		if limit and flt(row.cumulative_qty) > limit + 1e-6:
			frappe.throw(
				_("Row {0} ({1}): Cumulative Qty ({2}) exceeds contracted Qty ({3}).").format(
					row.idx, row.item_name, row.cumulative_qty, limit
				)
			)


def sync_source_billing(source_doctype, source_name, child_rows, qty_field, sign=1):
	"""Update billed_qty and billed_amount on BOQ or Subcontractor Contract on IPC submit/cancel."""
	src = frappe.get_doc(source_doctype, source_name)
	row_map = {r.name: r for r in src.items}
	total_billed = 0.0
	total_value = 0.0

	for ipc_row in child_rows:
		ref = ipc_row.get("source_row")
		if ref and ref in row_map:
			target = row_map[ref]
			target.billed_qty = max(0.0, flt(target.billed_qty) + sign * flt(ipc_row.current_qty))
			rate = flt(target.get("selling_rate") or target.get("rate"))
			target.billed_amount = flt(target.billed_qty) * rate
			target_limit = flt(target.get(qty_field))
			if hasattr(target, "progress_pct"):
				target.progress_pct = (flt(target.billed_qty) / target_limit * 100.0) if target_limit else 0.0

	for target in src.items:
		total_billed += flt(target.billed_amount)
		total_value += flt(target.get("selling_amount") or target.get("amount"))

	src.total_billed_amount = total_billed
	if hasattr(src, "overall_progress_pct"):
		src.overall_progress_pct = (total_billed / total_value * 100.0) if total_value else 0.0
	if total_billed >= total_value and total_value > 0:
		src.status = "Completed"
	elif total_billed > 0:
		src.status = "In Progress" if source_doctype == "BOQ" else "Active"
	else:
		src.status = "Approved" if source_doctype == "BOQ" else "Active"
	src.flags.ignore_validate_update_after_submit = True
	src.save(ignore_permissions=True)
