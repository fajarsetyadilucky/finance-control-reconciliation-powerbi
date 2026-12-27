"""
Memperbarui Finance_Control_Reconciliation.SemanticModel TMDL ke Bahasa Indonesia standar BPKAD:
1. Menjaga 4 RLS roles & diagramLayout.json Butterfly tetap utuh.
2. Menjamin QuoteStyle.Csv, dim_date sebagai Date Table, dan summarizeBy: none pada seluruh kolom atribut dimensi.
3. Mengganti 29 Measure DAX dengan nama & logika Bahasa Indonesia BPKAD yang sesuai 100% dengan CSV terbaru.
"""

from __future__ import annotations

import re
import uuid
from pathlib import Path

DEF_DIR = Path(
    r"D:\BOOTCAMP BUSSINESS INTELEGENCE & DATA ANALYST\project\portfolio BI Developer\powerbi"
    r"\Finance_Control_Reconciliation.SemanticModel\definition"
)
TABLES_DIR = DEF_DIR / "tables"


def deterministic_guid(name: str) -> str:
    return str(uuid.uuid5(uuid.NAMESPACE_DNS, f"fajar-bi-dev-id.{name}"))


def strip_variation_blocks(text: str) -> str:
    return re.sub(
        r"\n\t\tvariation Variation\r?\n\t\t\tisDefault\r?\n\t\t\trelationship: [^\r\n]+\r?\n\t\t\tdefaultHierarchy: [^\r\n]+\r?\n",
        "\n",
        text,
    )


def inject_sort_by_month(text: str, col_name: str) -> str:
    if f"sourceColumn: {col_name}\n\t\tsortByColumn: month_num" in text:
        return text
    target = f"\t\tsourceColumn: {col_name}\n"
    if target in text:
        return text.replace(target, f"{target}\t\tsortByColumn: month_num\n", 1)
    return text


def enforce_summarize_none(text: str, cols: list[str]) -> str:
    for col in cols:
        pattern = rf"(\tcolumn {re.escape(col)}\n(?:(?!\tcolumn |\tpartition ).)*?\t\tsummarizeBy: )sum\n"
        text = re.sub(pattern, r"\1none\n", text, flags=re.DOTALL)
    return text


def build_measures_block(specs: list[tuple[str, str, str | None, str]]) -> str:
    blocks = []
    for name, expr, fmt, folder in specs:
        guid = deterministic_guid(f"measure.{name}")
        fmt_line = f"\t\tformatString: {fmt}\n" if fmt else ""
        blocks.append(
            f"\tmeasure '{name}' = ```\n"
            f"\t\t\t\n"
            f"\t\t\t{expr}\n"
            f"\t\t\t```\n"
            f"{fmt_line}"
            f"\t\tdisplayFolder: {folder}\n"
            f"\t\tlineageTag: {guid}\n"
        )
    return "\n".join(blocks) + "\n"


def inject_measures_into_table(path: Path, specs: list[tuple[str, str, str | None, str]]) -> None:
    text = path.read_text(encoding="utf-8")
    lines = text.splitlines(keepends=True)
    prefix = "".join(lines[:2])
    body = "".join(lines[2:])
    col_pos = body.find("\tcolumn ")
    if col_pos != -1:
        body = body[col_pos:]
    measure_text = build_measures_block(specs)
    path.write_text(prefix + "\n" + measure_text + body.lstrip("\r\n"), encoding="utf-8")


def main() -> None:
    for tbl_name in (
        "dim_account.tmdl",
        "dim_date.tmdl",
        "dim_unit.tmdl",
        "fact_budget_plan.tmdl",
        "fact_financial_ledger.tmdl",
    ):
        p = TABLES_DIR / tbl_name
        txt = p.read_text(encoding="utf-8").replace("\r\n", "\n")
        txt = txt.replace("QuoteStyle.None", "QuoteStyle.Csv")
        txt = strip_variation_blocks(txt)
        p.write_text(txt, encoding="utf-8")

    # Pastikan semua atribut angka dimensi memakai summarizeBy: none
    unit_path = TABLES_DIR / "dim_unit.tmdl"
    unit_txt = unit_path.read_text(encoding="utf-8")
    unit_txt = unit_txt.replace(
        "\tcolumn target_absorption_pct\n\t\tdataType: int64\n\t\tformatString: 0",
        "\tcolumn target_absorption_pct\n\t\tdataType: double\n\t\tformatString: 0.0",
    )
    unit_txt = unit_txt.replace('{"target_absorption_pct", Int64.Type}', '{"target_absorption_pct", type number}')
    unit_txt = enforce_summarize_none(unit_txt, ["target_absorption_pct"])
    unit_path.write_text(unit_txt, encoding="utf-8")

    acc_path = TABLES_DIR / "dim_account.tmdl"
    acc_txt = enforce_summarize_none(acc_path.read_text(encoding="utf-8"), ["is_capex", "cap_threshold_idr", "alloc_weight"])
    acc_path.write_text(acc_txt, encoding="utf-8")

    date_path = TABLES_DIR / "dim_date.tmdl"
    date_txt = date_path.read_text(encoding="utf-8")
    if "\tdataCategory: Time\n" not in date_txt:
        date_txt = date_txt.replace("table dim_date\n", "table dim_date\n\tdataCategory: Time\n", 1)
    if "\tcolumn date_key\n\t\tdataType: dateTime\n\t\tisKey\n" not in date_txt:
        date_txt = date_txt.replace("\tcolumn date_key\n\t\tdataType: dateTime\n", "\tcolumn date_key\n\t\tdataType: dateTime\n\t\tisKey\n", 1)
    date_txt = inject_sort_by_month(date_txt, "month_name")
    date_txt = inject_sort_by_month(date_txt, "month_short")
    date_txt = enforce_summarize_none(
        date_txt,
        ["date_id", "year", "quarter_num", "month_num", "year_month_sort", "day_of_month", "is_month_end", "is_ytd_closed"],
    )
    date_path.write_text(date_txt, encoding="utf-8")

    # 29 Measure DAX Bahasa Indonesia Standar BPKAD
    budget_measures = [
        ("Total Pagu Anggaran", "SUM ( fact_budget_plan[approved_budget_idr] )", "#,##0", "01. Anggaran & Realisasi"),
        ("Pagu YTD (Jan-Nov)", "CALCULATE ( [Total Pagu Anggaran], dim_date[is_ytd_closed] = 1 )", "#,##0", "01. Anggaran & Realisasi"),
        ("Sisa Pagu Anggaran", "[Total Pagu Anggaran] - [Realisasi Tercatat (BKU)]", "#,##0", "01. Anggaran & Realisasi"),
        ("Serapan Anggaran %", "DIVIDE ( [Realisasi Tercatat (BKU)], [Total Pagu Anggaran], 0 )", "0.00%", "01. Anggaran & Realisasi"),
        ("Serapan YTD %", "DIVIDE ( [Realisasi Tercatat (BKU)], [Pagu YTD (Jan-Nov)], 0 )", "0.00%", "01. Anggaran & Realisasi"),
        ("Selisih vs Pagu YTD", "[Realisasi Tercatat (BKU)] - [Pagu YTD (Jan-Nov)]", "#,##0;(#,##0);0", "01. Anggaran & Realisasi"),
        ("Deviasi Pagu %", "DIVIDE ( [Selisih vs Pagu YTD], [Pagu YTD (Jan-Nov)], 0 )", "+0.00%;-0.00%;0.00%", "01. Anggaran & Realisasi"),
        (
            "Status Kontrol Unit",
            'VAR _abs = [Serapan YTD %]\n\t\t\tRETURN\n\t\t\t    SWITCH (\n\t\t\t        TRUE (),\n\t\t\t        ISBLANK ( [Total Pagu Anggaran] ), BLANK (),\n\t\t\t        _abs > 1.00, "Lampaui Pagu YTD",\n\t\t\t        _abs < 0.78, "Serapan Rendah (Idle)",\n\t\t\t        "Sesuai Target"\n\t\t\t    )',
            None,
            "01. Anggaran & Realisasi",
        ),
        ("Realisasi Tahun Lalu", "CALCULATE ( [Realisasi Tercatat (BKU)], SAMEPERIODLASTYEAR ( dim_date[date_key] ) )", "#,##0", "02. Tren Waktu (YoY & MoM)"),
        (
            "Pertumbuhan YoY %",
            "VAR _ly = [Realisasi Tahun Lalu]\n\t\t\tRETURN\n\t\t\t    DIVIDE ( [Realisasi Tercatat (BKU)] - _ly, _ly )",
            "+0.00%;-0.00%;0.00%",
            "02. Tren Waktu (YoY & MoM)",
        ),
        (
            "Pertumbuhan MoM %",
            "VAR _pm = CALCULATE ( [Realisasi Tercatat (BKU)], DATEADD ( dim_date[date_key], -1, MONTH ) )\n\t\t\tRETURN\n\t\t\t    DIVIDE ( [Realisasi Tercatat (BKU)] - _pm, _pm )",
            "+0.00%;-0.00%;0.00%",
            "02. Tren Waktu (YoY & MoM)",
        ),
        ("Kumulatif Realisasi YTD", "TOTALYTD ( [Realisasi Tercatat (BKU)], dim_date[date_key] )", "#,##0", "02. Tren Waktu (YoY & MoM)"),
    ]

    ledger_measures = [
        ("Realisasi Tercatat (BKU)", "SUM ( fact_financial_ledger[gross_ledger_idr] )", "#,##0", "03. Rekonsiliasi Kas & SP2D"),
        ("Dana Cair Bank (SP2D)", "SUM ( fact_financial_ledger[bank_settled_idr] )", "#,##0", "03. Rekonsiliasi Kas & SP2D"),
        ("Selisih Rekon Netto", "SUM ( fact_financial_ledger[recon_variance_idr] )", "#,##0", "03. Rekonsiliasi Kas & SP2D"),
        ("Realisasi Netto (Setelah Pajak)", "SUM ( fact_financial_ledger[net_ledger_idr] )", "#,##0", "03. Rekonsiliasi Kas & SP2D"),
        ("Total Transaksi", "COUNTROWS ( fact_financial_ledger )", "#,##0", "03. Rekonsiliasi Kas & SP2D"),
        (
            "Kasus Selisih Terbuka",
            'CALCULATE ( COUNTROWS ( fact_financial_ledger ), fact_financial_ledger[is_open_exception] = "Ya" )',
            "#,##0",
            "03. Rekonsiliasi Kas & SP2D",
        ),
        (
            "Nilai Selisih Terbuka",
            'CALCULATE ( [Selisih Rekon Netto], fact_financial_ledger[is_open_exception] = "Ya" )',
            "#,##0",
            "03. Rekonsiliasi Kas & SP2D",
        ),
        (
            "Kasus Kritis (>30 Hari)",
            'CALCULATE ( [Kasus Selisih Terbuka], fact_financial_ledger[aging_bucket] = ">30 Hari (Kritis)" )',
            "#,##0",
            "03. Rekonsiliasi Kas & SP2D",
        ),
        (
            "Tingkat Kecocokan Rekon %",
            'DIVIDE ( CALCULATE ( [Total Transaksi], fact_financial_ledger[recon_status] = "Cocok (Matched)" ), [Total Transaksi], 0 )',
            "0.00%",
            "03. Rekonsiliasi Kas & SP2D",
        ),
        ("Total Pajak Tercatat", "SUM ( fact_financial_ledger[tax_recorded_idr] )", "#,##0", "04. Audit Pajak & Belanja"),
        ("Total Pajak Seharusnya", "SUM ( fact_financial_ledger[tax_expected_idr] )", "#,##0", "04. Audit Pajak & Belanja"),
        ("Selisih Pajak", "[Total Pajak Tercatat] - [Total Pajak Seharusnya]", "#,##0;(#,##0);0", "04. Audit Pajak & Belanja"),
        (
            "Belanja Operasi (5.1)",
            'CALCULATE ( [Realisasi Tercatat (BKU)], dim_account[expense_class] = "5.1 - Belanja Operasi" )',
            "#,##0",
            "04. Audit Pajak & Belanja",
        ),
        (
            "Belanja Modal (5.2)",
            'CALCULATE ( [Realisasi Tercatat (BKU)], dim_account[expense_class] = "5.2 - Belanja Modal" )',
            "#,##0",
            "04. Audit Pajak & Belanja",
        ),
        ("Porsi Belanja Modal %", "DIVIDE ( [Belanja Modal (5.2)], [Realisasi Tercatat (BKU)], 0 )", "0.00%", "04. Audit Pajak & Belanja"),
        (
            "Total Temuan Audit",
            'CALCULATE ( COUNTROWS ( fact_financial_ledger ), fact_financial_ledger[governance_flag] <> "Bersih" )',
            "#,##0",
            "04. Audit Pajak & Belanja",
        ),
        (
            "Indikasi Salah Kamar (5.1/5.2)",
            'CALCULATE ( COUNTROWS ( fact_financial_ledger ), fact_financial_ledger[governance_flag] IN { "Indikasi Aset Modal di 5.1 Operasi", "Di Bawah Kapitalisasi di 5.2 Modal", "Barang Serah Masyarakat di 5.2 Modal" } )',
            "#,##0",
            "04. Audit Pajak & Belanja",
        ),
    ]

    inject_measures_into_table(TABLES_DIR / "fact_budget_plan.tmdl", budget_measures)
    inject_measures_into_table(TABLES_DIR / "fact_financial_ledger.tmdl", ledger_measures)
    print("PBIP_TMDL_INDONESIAN_UPDATED_OK", len(budget_measures) + len(ledger_measures), "measures")


if __name__ == "__main__":
    main()
