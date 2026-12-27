"""
Auditor Ketat Data Cleaning, Skema, Tipe Data, Duplikat & Konsistensi Bisnis
untuk 5 CSV Star Schema (Bahasa Indonesia BPKAD).
"""

from __future__ import annotations

import csv
import datetime as dt
import re
from collections import Counter
from pathlib import Path

DATA_DIR = Path(r"D:\BOOTCAMP BUSSINESS INTELEGENCE & DATA ANALYST\project\portfolio BI Developer\data")
ISO_DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def load_csv(name: str) -> list[dict]:
    with (DATA_DIR / name).open("r", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def check_clean_strings_and_nulls(name: str, rows: list[dict], nullable_cols: set[str] | None = None) -> None:
    nullable = nullable_cols or set()
    for i, r in enumerate(rows):
        for col, val in r.items():
            assert val is not None, f"{name} row {i} col {col} is None"
            assert val == val.strip(), f"{name} row {i} col {col} has whitespace: {val!r}"
            if col not in nullable:
                assert val != "", f"{name} row {i} col {col} is unexpectedly empty"


def main() -> None:
    dim_date = load_csv("dim_date.csv")
    dim_unit = load_csv("dim_unit.csv")
    dim_account = load_csv("dim_account.csv")
    fact_budget = load_csv("fact_budget_plan.csv")
    fact_ledger = load_csv("fact_financial_ledger.csv")

    check_clean_strings_and_nulls("dim_date.csv", dim_date)
    check_clean_strings_and_nulls("dim_unit.csv", dim_unit)
    check_clean_strings_and_nulls("dim_account.csv", dim_account)
    check_clean_strings_and_nulls("fact_budget_plan.csv", fact_budget)
    check_clean_strings_and_nulls("fact_financial_ledger.csv", fact_ledger, nullable_cols={"bank_settlement_date"})

    assert len(dim_date) == 730
    assert len({r["date_key"] for r in dim_date}) == 730
    assert len({r["date_id"] for r in dim_date}) == 730
    for r in dim_date:
        assert ISO_DATE_RE.match(r["date_key"])
        dt.date.fromisoformat(r["date_key"])
        int(r["date_id"])
        int(r["year"])
        int(r["quarter_num"])
        int(r["month_num"])
        int(r["year_month_sort"])
        int(r["day_of_month"])
        assert r["is_month_end"] in ("0", "1")
        assert r["is_ytd_closed"] in ("0", "1")

    assert len(dim_unit) == 26
    assert len({r["unit_key"] for r in dim_unit}) == 26
    assert len({r["unit_code"] for r in dim_unit}) == 26
    assert len({r["unit_name"] for r in dim_unit}) == 26
    assert len({r["rls_email"] for r in dim_unit}) == 26
    for r in dim_unit:
        float(r["target_absorption_pct"])

    assert len(dim_account) == 18
    assert len({r["account_key"] for r in dim_account}) == 18
    assert len({r["account_code"] for r in dim_account}) == 18
    assert len({r["account_name"] for r in dim_account}) == 18
    for r in dim_account:
        assert r["is_capex"] in ("0", "1")
        int(r["cap_threshold_idr"])
        float(r["alloc_weight"])

    assert len({r["budget_id"] for r in fact_budget}) == len(fact_budget)
    assert len({(r["date_key"], r["unit_key"], r["account_key"]) for r in fact_budget}) == len(fact_budget)

    assert len({r["tx_id"] for r in fact_ledger}) == len(fact_ledger)
    assert len({r["voucher_no"] for r in fact_ledger}) == len(fact_ledger)

    date_keys = {r["date_key"] for r in dim_date}
    unit_keys = {r["unit_key"] for r in dim_unit}
    acc_keys = {r["account_key"] for r in dim_account}

    for r in fact_budget:
        assert r["date_key"] in date_keys
        assert r["unit_key"] in unit_keys
        assert r["account_key"] in acc_keys
        assert int(r["approved_budget_idr"]) > 0

    recon_counts = Counter()
    gov_counts = Counter()
    aging_counts = Counter()
    open_null_dates = 0

    for r in fact_ledger:
        assert r["date_key"] in date_keys
        assert r["unit_key"] in unit_keys
        assert r["account_key"] in acc_keys
        assert ISO_DATE_RE.match(r["date_key"])
        dt.date.fromisoformat(r["date_key"])

        gross = int(r["gross_ledger_idr"])
        tax_rec = int(r["tax_recorded_idr"])
        tax_exp = int(r["tax_expected_idr"])
        net = int(r["net_ledger_idr"])
        settled = int(r["bank_settled_idr"])
        var = int(r["recon_variance_idr"])
        aging_days = int(r["aging_days"])

        assert gross > 0 and tax_rec >= 0 and tax_exp >= 0 and settled >= 0
        assert gross - tax_rec == net
        assert gross - settled == var

        if settled == 0:
            assert r["bank_settlement_date"] == ""
            assert r["recon_status"] == "Beda Waktu (Cutoff)"
            open_null_dates += 1
        else:
            assert ISO_DATE_RE.match(r["bank_settlement_date"])
            dt.date.fromisoformat(r["bank_settlement_date"])

        if r["recon_status"] == "Cocok (Matched)":
            assert var == 0
            assert r["is_open_exception"] == "Tidak"
            assert aging_days == 0
            assert r["aging_bucket"] == "Selesai / Cair"
        else:
            assert var != 0
            assert r["is_open_exception"] == "Ya"
            assert aging_days > 0
            assert r["aging_bucket"] in ("0-7 Hari", "8-30 Hari", ">30 Hari (Kritis)")

        if tax_rec != tax_exp:
            assert r["recon_status"] == "Selisih Pembulatan Pajak"
            assert r["governance_flag"] == "Selisih Pembulatan Pajak"
        else:
            assert r["governance_flag"] != "Selisih Pembulatan Pajak"

        recon_counts[r["recon_status"]] += 1
        gov_counts[r["governance_flag"]] += 1
        if r["is_open_exception"] == "Ya":
            aging_counts[r["aging_bucket"]] += 1

    for expected_status in ("Cocok (Matched)", "Beda Waktu (Cutoff)", "Selisih Pembulatan Pajak", "Salah Catat BKU OPD"):
        assert recon_counts[expected_status] > 0

    for expected_aging in ("0-7 Hari", "8-30 Hari", ">30 Hari (Kritis)"):
        assert aging_counts[expected_aging] > 0

    for expected_gov in (
        "Bersih",
        "Indikasi Aset Modal di 5.1 Operasi",
        "Di Bawah Kapitalisasi di 5.2 Modal",
        "Selisih Pembulatan Pajak",
    ):
        assert gov_counts[expected_gov] > 0

    print("100%_ID_DATA_CLEANING_PASSED")
    print(f"Nullable bank_settlement_date (only where bank_settled_idr=0): {open_null_dates}")
    print("Recon counts:", dict(recon_counts))
    print("Aging counts (Open):", dict(aging_counts))
    print("Governance flags:", dict(gov_counts))


if __name__ == "__main__":
    main()
