# Copyright (c) 2026, TDP and contributors
# For license information, please see license.txt

from frappe.model.document import Document
from frappe.utils import flt


class SiteDailyReport(Document):
	def validate(self):
		total_mh = 0.0
		for row in self.labor_logs:
			row.total_man_hours = flt(row.headcount) * flt(row.hours_worked)
			total_mh += flt(row.total_man_hours)
		self.total_man_hours = total_mh
