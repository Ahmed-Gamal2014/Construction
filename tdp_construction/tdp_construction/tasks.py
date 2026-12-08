# Copyright (c) 2026, TDP and contributors
# For license information, please see license.txt

import frappe
from frappe.utils import add_days, getdate, today


def update_compliance_statuses():
	"""Daily job to refresh Valid / Expiring Soon (<=30 days) / Expired statuses on KSA Compliance Documents."""
	now = getdate(today())
	soon = getdate(add_days(now, 30))
	docs = frappe.get_all("KSA Compliance Document", fields=["name", "expiry_date", "status"])
	for d in docs:
		if not d.expiry_date:
			continue
		exp = getdate(d.expiry_date)
		if exp < now:
			new_status = "Expired"
		elif exp <= soon:
			new_status = "Expiring Soon"
		else:
			new_status = "Valid"
		if new_status != d.status:
			frappe.db.set_value("KSA Compliance Document", d.name, "status", new_status, update_modified=False)
