# Panduan Susun Visual 3 Halaman, RLS & Uji UAT (Bahasa Indonesia Standar BPKAD)

Seluruh 5 tabel CSV (26 nama OPD Indonesia, 18 kode rekening `5.1/5.2`, status rekon, aging), **Butterfly Star Schema**, **4 Role RLS**, dan **29 Measure DAX berbahasa Indonesia** sudah terpasang rapi di `Finance_Control_Reconciliation.pbip`.

---

## Langkah 1 — Buka `.pbip` & Klik `Refresh` Sekali
1. Buka `Finance_Control_Reconciliation.pbip` di Power BI Desktop.
2. Klik **`Refresh now`** (atau **`Refresh`** di ribbon Home) agar ke-5 CSV berbahasa Indonesia terbaru termuat ke model &rarr; tekan **`Ctrl + S`**.

---

## Langkah 2 — Susun Halaman 1 (`Kontrol Anggaran & Serapan`)
1. Klik kanan `Page 1` &rarr; **Rename page** menjadi **`Kontrol Anggaran & Serapan`**.
2. **Judul (Text Box Kiri Atas):** **`DASHBOARD KONTROL ANGGARAN & SERAPAN 26 OPD (BPKAD)`**
   *(Subjudul kecil: `Simulasi Rekonstruksi Tata Kelola Keuangan Daerah • TA 2025–2026`)*
3. **3 Slicer Sejajar (Kanan Atas):**
   * `dim_date[year]` (*Style: Tile/Dropdown*, pilih **`2026`**)
   * `dim_unit[sector_group]` (*Pelayanan Dasar / Infrastruktur & Ekonomi / Tata Kelola & Pemerintahan*)
   * `dim_account[expense_class]` (*5.1 - Belanja Operasi / 5.2 - Belanja Modal*)
4. **4–5 KPI Card Berjajar:**
   * `Total Pagu Anggaran` &rarr; (`2.84T` / `2,839,994,000,000`)
   * `Realisasi Tercatat (BKU)` &rarr; (`2.24T` / `2,244,676,780,000`)
   * `Serapan Anggaran %` &rarr; (`79.04%`)
   * `Sisa Pagu Anggaran` &rarr; (`595.32bn`)
   * *(Card kecil ujung kanan)*: `Pertumbuhan YoY %`
5. **Grafik Kiri (`Clustered Column Chart` — Tren Pagu vs Realisasi Bulanan):**
   * X-axis: `dim_date[month_short]` (`Jan` s/d `Des`)
   * Y-axis: `Total Pagu Anggaran` & `Realisasi Tercatat (BKU)`
6. **Grafik Kanan (`Clustered Bar Chart` — Ranking Serapan 26 OPD):**
   * Y-axis: `dim_unit[unit_name]`
   * X-axis: `Serapan YTD %`
7. **Tabel Bawah (`Table` — Status Kontrol per OPD):**
   * Kolom: `dim_unit[unit_name]`, `Total Pagu Anggaran`, `Realisasi Tercatat (BKU)`, `Serapan YTD %`, `Status Kontrol Unit`, `Pertumbuhan YoY %`.

---

## Langkah 3 — Susun Halaman 2 (`Rekonsiliasi BKU vs SP2D`) *(Nilai Jual ke Prudential!)*
1. Klik **`+`** &rarr; Rename menjadi **`Rekonsiliasi BKU vs SP2D`**.
2. Copy-paste 3 Slicer dari Halaman 1 ke Halaman 2 (*pilih Sync slicers*).
3. **4 KPI Card Atas:**
   * `Realisasi Tercatat (BKU)` • `Dana Cair Bank (SP2D)` • **`Selisih Rekon Netto`** (`20.45bn` / `20,451,330,603`) • **`Kasus Selisih Terbuka`** (`324`) *(+ `Kasus Kritis (>30 Hari)` = `199`)*.
4. **Grafik Kiri (`Clustered Bar Chart` — Jenis Penyebab Selisih):**
   * Y-axis: `fact_financial_ledger[recon_status]` *(Di panel Filters visual ini, hapus centang `Cocok (Matched)`)*
   * X-axis: `Nilai Selisih Terbuka`
5. **Grafik Kanan (`Clustered Column Chart` — Umur Selisih Belum Selesai):**
   * X-axis: `fact_financial_ledger[aging_bucket]` *(Filter visual: `is_open_exception` = **`Ya`**)*
   * Y-axis: `Kasus Selisih Terbuka`
6. **Tabel Tindak Lanjut Bawah (`Table`):**
   * Filter visual: `is_open_exception` = **`Ya`**.
   * Kolom: `voucher_no`, `date_key`, `dim_unit[unit_name]`, `recon_status`, `aging_bucket`, `gross_ledger_idr`, `bank_settled_idr`, `recon_variance_idr`, `exception_root_cause`, `pic_owner`.

---

## Langkah 4 — Susun Halaman 3 (`Audit Belanja & Pajak`)
1. Klik **`+`** &rarr; Rename menjadi **`Audit Belanja & Pajak`**.
2. Copy-paste 3 Slicer (*Sync*).
3. **4 KPI Card Atas:**
   * `Belanja Operasi (5.1)` • `Belanja Modal (5.2)` • `Porsi Belanja Modal %` • `Total Temuan Audit` *(+ `Indikasi Salah Kamar (5.1/5.2)`)*.
4. **Grafik Kiri (`Stacked Bar Chart` — Komposisi 5.1 Operasi vs 5.2 Modal):**
   * Y-axis: `dim_unit[sector_group]` | Legend: `dim_account[expense_class]` | X-axis: `Realisasi Tercatat (BKU)`.
5. **Grafik Kanan (`Clustered Bar Chart` — Ringkasan Temuan Audit):**
   * Y-axis: `fact_financial_ledger[governance_flag]` *(Filter visual: keluarkan `Bersih`)* | X-axis: `Total Transaksi`.
6. **Tabel Temuan Audit Bawah (`Table`):**
   * Filter visual: `governance_flag` bukan `Bersih`.
   * Kolom: `voucher_no`, `dim_unit[unit_name]`, `dim_account[account_code]`, `dim_account[expense_class]`, `tx_description`, `gross_ledger_idr`, `tax_expected_idr`, `tax_recorded_idr`, `governance_flag`.

---

## Langkah 5 — Uji UAT Angka & Demo RLS (`Target Selisih = Rp 0`)
Cocokkan Card Halaman 1–2 (`year = 2026`) dengan `docs/UAT_CONTROL_SUMMARY.md`, lalu uji **`Modeling → View as → Unit_01_Head`** (`Dinas Kesehatan (Simulasi)` — Pagu `217,611,000,000`, Realisasi `179,482,760,000`).
