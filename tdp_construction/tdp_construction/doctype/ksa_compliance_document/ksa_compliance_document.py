# Copyright (c) 2026, TDP and contributors
# For license information, please see license.txt

from frappe.model.document import Document
from frappe.utils import add_days, getdate, today


class KSAComplianceDocument(Document):
	def validate(self):
		if self.expiry_date:
			now = getdate(today())
			soon = getdate(add_days(now, 30))
			exp = getdate(self.expiry_date)
			if exp < now:
				self.status = "Expired"
			elif exp <= soon:
				self.status = "Expiring Soon"
			else:
				self.status = "Valid"
