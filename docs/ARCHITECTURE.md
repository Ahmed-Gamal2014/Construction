# Architecture & Data Model — TDP Construction (KSA)

## DocTypes

| DocType | Type | Naming Series | Purpose |
|---|---|---|---|
| `TDP Construction Settings` | Single | — | Company defaults (15% KSA VAT, VAT/Income/Expense accounts, retention %, advance recovery %) |
| `CSI Code` | Master | `field:code` | Hierarchical CSI MasterFormat codes |
| `WBS` | Master | `WBS-.YYYY.-.#####` | Project Work Breakdown Structure with budget, committed, actual & variance rollups |
| `WBS Budget Line` | Child | — | Optional itemized budget lines by cost category & CSI code on `WBS` |
| `BOQ` | Submittable | `BOQ-.YYYY.-.#####` | Client Bill of Quantities linked to Project & Customer |
| `BOQ Item` | Child | — | BOQ line items with cost, selling, budget, billed qty/amount & progress % |
| `BOQ Item Cost Estimate` | Submittable | `EST-.YYYY.-.#####` | Detailed unit/total cost buildup for a BOQ item |
| `BOQ Cost Estimate Line` | Child | — | Resource breakdown (`Material`, `Labor`, `Equipment`, `Subcontract`, `Overhead`) with wastage % |
| `BOQ WBS Allocation` | Submittable | `ALLOC-.YYYY.-.#####` | Many-to-Many split of a `BOQ Item` across multiple `WBS` & `CSI Code` rows |
| `BOQ WBS Allocation Item` | Child | — | WBS/CSI allocation percentages, quantities, cost budget & selling value |
| `Client IPC` | Submittable | `IPC-.YYYY.-.#####` | Interim Payment Certificate for Client billing → creates `Sales Invoice` |
| `Client IPC Item` | Child | — | Previous, current & cumulative billed quantities and amounts |
| `Subcontractor Contract` | Submittable | `SUBC-.YYYY.-.#####` | Subcontract agreement with line-level `WBS` & `CSI Code` mapping |
| `Subcontract Item` | Child | — | Subcontract scope, rates, WBS/CSI tags & billed tracking |
| `Subcontractor IPC` | Submittable | `SIPC-.YYYY.-.#####` | Subcontractor payment certificate → creates `Purchase Invoice` |
| `Subcontractor IPC Item` | Child | — | Certified subcontractor work quantities & amounts |
| `Site Daily Report` | Submittable | `SDR-.YYYY.-.#####` | Daily site log (weather, HSE incidents, labor, equipment, materials) |
| `Daily Report Labor` | Child | — | Trade headcount & man-hours |
| `Daily Report Equipment` | Child | — | Equipment hours & fuel consumption |
| `Daily Report Material` | Child | — | Site material consumption |
| `Construction Equipment` | Master | `EQP-.#####` | Fleet register with Istimara & insurance expiry |
| `KSA Compliance Document` | Master | `KSA-DOC-.YYYY.-.#####` | KSA regulatory & ID documents with daily auto-expiry status |

---

## Many-to-Many Relationships & Rollup Rules

1. **`BOQ Item` ↔ `WBS` ↔ `CSI Code`**:
   - When a `BOQ Item` has a submitted `BOQ WBS Allocation` (requiring `100%` allocation), `WBS` rolls up `allocated_cost_budget` and `allocated_selling_value` from `BOQ WBS Allocation Item`.
   - When no `BOQ WBS Allocation` exists for that `BOQ Item`, `WBS` falls back to `BOQ Item.wbs` — preventing double-counting.
2. **`Subcontractor Contract` ↔ `WBS` ↔ `CSI Code`**:
   - Each `Subcontract Item` row can reference its own `WBS` and `CSI Code`.
   - `WBS` aggregates `committed_cost` and `actual_cost` from `Subcontract Item` rows (with header fallback only when no line-level `wbs` is populated).

---

## IPC Financial Formula

Used consistently for both `Client IPC` and `Subcontractor IPC`:

1. `Gross Current = SUM(current_qty * rate)`
2. `Retention = Gross Current * (retention_pct / 100)`
3. `Advance Recovery = Gross Current * (advance_recovery_pct / 100)`
4. `Net Before VAT = Gross Current - Retention - Advance Recovery - Deductions/Back Charges`
5. `VAT Amount = Net Before VAT * (vat_pct / 100)` *(default `15%` KSA VAT)*
6. `Net Payable = Net Before VAT + VAT Amount`

---

## Roles & Permissions

- **`System Manager`**, **`Projects Manager`**, **`Accounts Manager`**: Full operational and submission control.
- **`Projects User`**: Operational entry without submission/deletion.
- **`Quality Control Team`**: Create/submit `Site Daily Report` and `Quality Inspection`; create/edit `KSA Compliance Document` and `Construction Equipment`; read/report on `Project`, `BOQ`, `BOQ Item Cost Estimate`, `WBS`, `CSI Code`, `Client IPC`, `Subcontractor Contract`, `Subcontractor IPC`, and `Project BOQ vs Billed Summary`.

---

## Scheduled Tasks

- **Daily (`scheduler_events["daily"]`)**: `tdp_construction.tdp_construction.tasks.update_compliance_statuses` updates `KSA Compliance Document.status` to `Valid`, `Expiring Soon` (≤ 30 days), or `Expired`.
