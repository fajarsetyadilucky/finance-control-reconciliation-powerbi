# Finance Control & Cash Reconciliation Dashboard (Power BI PBIP / TMDL)

End-to-end Business Intelligence portfolio project simulating **Government Financial Control (BPKAD & 26 OPD)** across **Budget Absorption (Pagu vs. Realisasi BKU)**, **BKU–SP2D Bank Cash Reconciliation**, and **Capital vs. Operational Expenditure & Tax Audit**, built using **Power BI Project (`PBIP` / `TMDL`)**, **DAX**, **Row-Level Security (RLS)**, and **Python** deterministic data generation & UAT verification.

---

## Dashboard Preview

### 1. Kontrol Anggaran & Serapan 26 OPD
![Kontrol Anggaran dan Serapan](docs/images/01_kontrol_anggaran_serapan.png)

### 2. Rekonsiliasi Kas BKU vs SP2D Bank
![Rekonsiliasi Kas BKU vs SP2D Bank](docs/images/02_rekonsiliasi_bku_sp2d.png)

### 3. Audit Belanja (5.1/5.2) & Pajak
![Audit Belanja dan Pajak](docs/images/03_audit_belanja_pajak.png)

---

## Business Problem & Objectives

Regional financial management teams often face three recurring blind spots:
1. **Budget Absorption Lag:** Identifying which agencies (OPD) have low Year-to-Date (YTD) budget absorption or idle funds early enough to intervene.
2. **BKU vs. Bank SP2D Discrepancies:** Detecting cut-off timing differences, OPD bookkeeping errors, and rounding mismatches before they turn into audit findings (`> 30 days` critical aging).
3. **Expenditure Misclassification & Tax Gaps:** Flagging potential misclassification between Operational (`5.1`) and Capital (`5.2`) accounts (e.g., capital assets expensed as operational, items below capitalization threshold, or tax rounding variances).

---

## Repository Structure

```text
├── data/                                   # Deterministic Star Schema CSV datasets (Seed=20261202)
│   ├── dim_date.csv                        # 730 rows (2025–2026 calendar)
│   ├── dim_unit.csv                        # 26 rows (26 OPD units)
│   ├── dim_account.csv                     # 18 rows (11 Operational + 7 Capital accounts)
│   ├── fact_budget_plan.csv                # 10,200 budget plan rows
│   └── fact_financial_ledger.csv           # 26,010 ledger & bank settlement rows
├── docs/                                   # Architecture blueprints, DAX/TMDL ref, RLS guide & UAT summary
│   ├── BLUEPRINT_FINANCE_DASHBOARD_BI_*
│   ├── DAX_AND_TMDL_REFERENCE.{md,pdf}
│   ├── END_TO_END_BI_FLOW.{md,pdf}
│   ├── POWERBI_BUILD_AND_RLS_GUIDE.md
│   ├── PRESENTASI_DASHBOARD_REFERENCE.{md,pdf}
│   └── UAT_CONTROL_SUMMARY.md
├── powerbi/                                # Power BI Project (PBIP) source & custom Dark Cyan themes
│   ├── Finance_Control_ReconciliationIIII.pbip
│   ├── Finance_Control_ReconciliationIIII.Report/
│   ├── Finance_Control_ReconciliationIIII.SemanticModel/
│   ├── BPKAD_Dark_Cyan_Cockpit.json
│   └── BPKAD_Executive_Theme.json
└── scripts/                                # Python ETL/generator, UAT control checker & PBIP helpers
    ├── generate_finance_star_schema.py
    ├── uat_verify_dataset.py
    └── update_pbip_semantic_model.py
```

---

## Key Metrics & Verified UAT Control Numbers (Cut-off YTD: `2026-11-30`)

All dataset numbers are deterministically generated (`Seed=20261202`) and reconciled against Python UAT control totals (`0` variance):

| Fiscal Year | Total Budget (Pagu) | BKU Realization | Absorption % | Bank SP2D Settled | Net Reconciliation Variance |
| :---: | ---: | ---: | ---: | ---: | ---: |
| **2025** | Rp 2,649,990,000,000 | Rp 2,308,618,190,000 | 87.12% | Rp 2,308,618,190,000 | Rp 0 |
| **2026** | Rp 2,839,994,000,000 | Rp 2,244,676,780,000 | 79.04% | Rp 2,224,225,449,397 | Rp 20,451,330,603 |
| **2025+2026** | Rp 5,489,984,000,000 | Rp 4,553,294,970,000 | 82.94% | Rp 4,532,843,639,397 | Rp 20,451,330,603 |

### TA 2026 Highlights
- **Open Exceptions (`is_open_exception = Ya`):** `324` cases (`199` critical `>30` days, `77` aged `8–30` days, `48` aged `0–7` days).
- **Root Causes of Variance:** Timing cut-off (`63` tx), OPD BKU misrecording (`44` tx), and tax rounding (`217` tx).
- **Governance & Audit Flags:** `52` indications of capital assets in Operational `5.1`, `79` items below capitalization threshold in `5.2`, `2` community-handed goods in `5.2`, and `217` tax rounding discrepancies.

---

## Technical Highlights

- **Star Schema Data Model:** Clean separation of `dim_date`, `dim_unit`, `dim_account` with `fact_budget_plan` and `fact_financial_ledger`.
- **Source-Controlled Power BI (`PBIP` + `TMDL`):** Report layout, theme JSON (`BPKAD_Dark_Cyan_Cockpit.json`), and semantic model stored as readable text/JSON definitions rather than opaque binaries.
- **Row-Level Security (RLS):** Role-based filtering per OPD (`UNIT_01` – `UNIT_26`) documented in [docs/POWERBI_BUILD_AND_RLS_GUIDE.md](docs/POWERBI_BUILD_AND_RLS_GUIDE.md).
- **Automated UAT Validation:** `scripts/uat_verify_dataset.py` verifies dataset integrity and control totals before publishing.

---

## How to Open & Run Locally

1. Clone this repository:
   ```bash
   git clone https://github.com/fajarsetyadilucky/finance-control-reconciliation-powerbi.git
   ```
2. *(Optional)* Regenerate or verify the dataset with Python:
   ```bash
   python scripts/uat_verify_dataset.py
   ```
3. Open `powerbi/Finance_Control_ReconciliationIIII.pbip` in **Power BI Desktop** (ensure **Power BI Project (PBIP)** preview feature is enabled if using an older Power BI Desktop version).

---

## Author

**Fajar Setyadi** — BI Developer & Data Analyst  
GitHub: [@fajarsetyadilucky](https://github.com/fajarsetyadilucky)
