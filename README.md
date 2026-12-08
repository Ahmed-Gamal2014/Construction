# TDP Construction (KSA)

Custom **Frappe / ERPNext v16** application built for **TDP (Trading & Development Partnership)** in the Kingdom of Saudi Arabia (KSA). It covers the full construction lifecycle starting from the Client BOQ through WBS & CSI classification, itemized cost estimating, budgeting, subcontracting, site daily reporting, quality control, fleet & KSA compliance tracking, and progress billing (IPC) with **15% KSA VAT**.

---

## Key Features

- **Client-BOQ-First Workflow:** Enter or import the Client **BOQ** (`BOQ`) first, then break down and estimate costs.
- **CSI MasterFormat & WBS:** Hierarchical **CSI Code** (`CSI Code`) and **WBS** (`WBS`) with itemized **WBS Budget Lines** (`WBS Budget Line`) and automatic cost/commitment rollups.
- **Many-to-Many Allocation:** Split a single Client BOQ Item across multiple WBS zones and CSI Codes via **BOQ WBS Allocation** (`BOQ WBS Allocation`), and link **Subcontractor Contract** line items (`Subcontract Item`) to multiple WBS & CSI Codes without double-counting.
- **Item Cost Estimating:** **BOQ Item Cost Estimate** (`BOQ Item Cost Estimate`) breaks any BOQ item into Material, Labor, Equipment, Subcontract, and Overhead lines with wastage %, indirect overhead %, contingency %, and markup %, syncing unit cost and budget back to the BOQ & WBS on submit.
- **Progress Billing (Client & Subcontractor IPC):** Prevents over-billing beyond contracted quantities, calculates **Retention**, **Advance Recovery**, **Back Charges / Deductions**, and **15% KSA VAT**, and creates ERPNext **Sales Invoices** and **Purchase Invoices** directly.
- **Site Daily Reports & QC:** **Site Daily Report** (`Site Daily Report`) tracks weather, HSE incidents, labor man-hours, equipment hours/fuel, and material consumption. Includes the **`Quality Control Team`** role for site reporting and ERPNext `Quality Inspection`.
- **KSA Compliance & Fleet:** **KSA Compliance Document** (`KSA Compliance Document`) tracks CR, ZATCA VAT, GOSI, Saudization (Nitaqat), Baladiya, Civil Defense, Iqama, etc., with a daily scheduler updating `Valid` / `Expiring Soon` (≤30 days) / `Expired`. **Construction Equipment** (`Construction Equipment`) tracks owned/rented fleet, project assignment, Istimara, and insurance expiry.
- **Reporting & Workspace:** Includes the **Project BOQ vs Billed Summary** script report and the **TDP Construction** Desk Workspace (`/desk/tdp-construction`).

---

## Requirements

- Frappe Framework **v16**
- ERPNext **v16**
- Python **3.10+**

---

## Installation

Inside your Frappe bench directory:

```bash
bench get-app https://github.com/Ahmed-Gamal2014/Construction.git
bench --site <your-site> install-app tdp_construction
bench --site <your-site> migrate
bench --site <your-site> clear-cache
bench restart
```

---

## End-to-End Cycle (Client BOQ First)

1. **Client BOQ (`BOQ`)** — Enter the Client BOQ with `Project`, `Customer`, `qty`, and `selling_rate`.
2. **Classification & WBS (`CSI Code`, `WBS`)** — Create MasterFormat `CSI Code`s and project `WBS` elements.
3. **WBS Allocation (`BOQ WBS Allocation`)** — *(Optional)* On `BOQ`, use **Create → Allocate Item to WBS** to split any BOQ item across multiple `WBS` & `CSI Code` entries by `%` or `Qty`.
4. **Cost Estimating (`BOQ Item Cost Estimate`)** — On `BOQ`, use **Create → Estimate Item Cost** to build itemized resource costs; submitting syncs `cost_rate`, `budget_amount`, `wbs`, and `csi_code` to `BOQ Item` and refreshes `WBS`.
5. **Subcontracting (`Subcontractor Contract` → `Subcontractor IPC` → `Purchase Invoice`)** — Issue subcontract packages mapped per line to `WBS` & `CSI Code`, certify progress with retention & 15% KSA VAT, and generate `Purchase Invoice`s.
6. **Site Execution, Fleet & QC (`Site Daily Report`, `Quality Inspection`, `Construction Equipment`, `KSA Compliance Document`)** — Log daily progress, QA/QC inspections (`Quality Control Team`), fleet usage, and KSA document expiries.
7. **Client Progress Billing (`Client IPC` → `Sales Invoice`)** — On `BOQ`, use **Create → Create Client IPC**, certify period quantities, apply retention/advance recovery & 15% KSA VAT, and generate the ERPNext `Sales Invoice`.
8. **Cost Control & Reporting** — Review `WBS` budget vs. committed vs. actual variance and the **Project BOQ vs Billed Summary** report.

---

## Documentation

- [Architecture, DocTypes & Data Model](docs/ARCHITECTURE.md)

---

## License

MIT — See [license.txt](license.txt).
