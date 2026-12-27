# End-to-End BI Flow
## Finance Control & Reconciliation Dashboard — Alur Hulu ke Hilir
*Teknis lengkap dari bangun dataset hingga dashboard siap presentasi*

---

## TAHAP 1 — BANGUN DATASET (DUMMY / SIMULASI)

### Tujuan
Membuat data simulasi yang merepresentasikan kondisi nyata keuangan daerah — deterministik, konsisten, dan dapat diverifikasi.

### Spesifikasi Data
- **Seed:** 20261202 — setiap generate ulang hasilnya identik
- **Cut-off YTD:** 2026-11-30 (data 2026 sampai November saja)
- **Cakupan:** 26 OPD, 2 tahun anggaran (2025–2026), 18 kode rekening

### 5 File CSV yang Dibangun

| File | Baris | Isi |
|------|-------|-----|
| `dim_date.csv` | 730 | Kalender harian 2025–2026, kolom month_short, is_ytd_closed, year |
| `dim_unit.csv` | 26 | Master OPD — unit_key, unit_name, sector_group |
| `dim_account.csv` | 18 | Kode rekening — account_key, account_code, expense_class (5.1/5.2) |
| `fact_budget_plan.csv` | 10,200 | Rencana anggaran per OPD per bulan per rekening |
| `fact_financial_ledger.csv` | 26,010 | Transaksi realisasi lengkap dengan flag audit dan rekon |

### Kolom Kunci di fact_financial_ledger

| Kolom | Tipe | Fungsi |
|-------|------|--------|
| `gross_ledger_idr` | Int64 | Nilai transaksi BKU (Realisasi OPD) |
| `bank_settled_idr` | Int64 | Nilai yang cair di bank (SP2D) |
| `recon_variance_idr` | Int64 | Selisih BKU vs SP2D |
| `recon_status` | Text | Cocok / Beda Waktu / Salah Catat / Selisih Pajak |
| `is_open_exception` | Text | Ya / Tidak — flag kasus belum selesai |
| `aging_days` | Int64 | Umur kasus dalam hari |
| `aging_bucket` | Text | 0-7 Hari / 8-30 Hari / lebih dari 30 Hari (Kritis) |
| `governance_flag` | Text | Bersih / Indikasi Aset Modal di 5.1 / Di Bawah Kapitalisasi / dll |
| `exception_root_cause` | Text | Penyebab teknis selisih |
| `pic_owner` | Text | Penanggung jawab penyelesaian |

---

## TAHAP 2 — ETL (EXTRACT, TRANSFORM, LOAD)

### Extract
5 file CSV di-load ke Power Query menggunakan:
```
Csv.Document(File.Contents("...path/nama_file.csv"),
    [Delimiter=",", Columns=N, QuoteStyle=QuoteStyle.Csv])
```

### Transform
```
1. Table.PromoteHeaders  → baris pertama jadi nama kolom
2. Table.TransformColumnTypes → set tipe data per kolom
   - date_key        → type date
   - gross_ledger_idr → Int64.Type
   - unit_key         → type text
   - Locale: "en-US"  → konsistensi parsing angka & tanggal
```

### Load
- 5 tabel dimuat ke **Semantic Model** Power BI
- Mode: **Import** — data di-cache untuk performa query optimal
- Relasi antar tabel dibangun membentuk **Star Schema**

### Star Schema
```
         dim_date
             |
dim_unit ——— fact_financial_ledger ——— dim_account
             |
         fact_budget_plan
             |
         dim_date + dim_unit + dim_account
```

### Relasi Tabel
| Dari | Ke | Kolom | Kardinalitas |
|------|----|-------|--------------|
| dim_date | fact_financial_ledger | date_key | 1 ke banyak |
| dim_date | fact_budget_plan | date_key | 1 ke banyak |
| dim_unit | fact_financial_ledger | unit_key | 1 ke banyak |
| dim_unit | fact_budget_plan | unit_key | 1 ke banyak |
| dim_account | fact_financial_ledger | account_key | 1 ke banyak |
| dim_account | fact_budget_plan | account_key | 1 ke banyak |

---

## TAHAP 3 — DAX MEASURES (29 MEASURE)

### Folder 01 — Anggaran & Realisasi (dari fact_budget_plan)

| Measure | Formula Singkat | Hasil TA 2026 |
|---------|----------------|---------------|
| Total Pagu Anggaran | SUM(approved_budget_idr) | Rp 2.84 T |
| Realisasi Tercatat (BKU) | SUM(gross_ledger_idr) | Rp 2.24 T |
| Serapan Anggaran % | Realisasi / Pagu | 79.04% |
| Sisa Pagu Anggaran | Pagu - Realisasi | Rp 595 M |
| Pagu YTD (Jan-Nov) | CALCULATE Pagu, is_ytd_closed=1 | Hanya bulan tutup (Jan-Nov) |
| Serapan YTD % | Realisasi / Pagu YTD | Berubah per filter bulan |
| Status Kontrol Unit | SWITCH serapan > rendah > target | Teks status per OPD |
| Pertumbuhan YoY % | (2026 - 2025) / 2025 | -2.02% |

### Folder 02 — Tren Waktu

| Measure | Formula Singkat |
|---------|----------------|
| Realisasi Tahun Lalu | CALCULATE BKU, SAMEPERIODLASTYEAR |
| Pertumbuhan MoM % | CALCULATE BKU, DATEADD -1 MONTH |
| Kumulatif Realisasi YTD | TOTALYTD BKU |

### Folder 03 — Rekonsiliasi Kas & SP2D (dari fact_financial_ledger)

| Measure | Formula Singkat | Hasil TA 2026 |
|---------|----------------|---------------|
| Dana Cair Bank (SP2D) | SUM(bank_settled_idr) | Rp 2.22 T |
| Selisih Rekon Netto | SUM(recon_variance_idr) | Rp 20.45 M |
| Kasus Selisih Terbuka | COUNTROWS, is_open_exception=Ya | 324 |
| Nilai Selisih Terbuka | CALCULATE Selisih Rekon, is_open_exception=Ya | Bagian dari Rp 20.45 M |
| Kasus Kritis (lebih 30 Hari) | CALCULATE Kasus Terbuka, aging_bucket=Kritis | 199 |
| Tingkat Kecocokan Rekon % | Matched / Total Transaksi | 96.86% (12,196/12,520) |
| Total Transaksi | COUNTROWS | 26,010 |

### Folder 04 — Audit Pajak & Belanja

| Measure | Formula Singkat | Hasil TA 2026 |
|---------|----------------|---------------|
| Belanja Operasi (5.1) | CALCULATE BKU, expense_class=5.1 | Rp 1.79 T |
| Belanja Modal (5.2) | CALCULATE BKU, expense_class=5.2 | Rp 455.15 M |
| Porsi Belanja Modal % | Modal / Total BKU | 20.28% |
| Total Pajak Tercatat | SUM(tax_recorded_idr) | — |
| Total Pajak Seharusnya | SUM(tax_expected_idr) | — |
| Selisih Pajak | Tercatat - Seharusnya | — |
| Total Temuan Audit | COUNTROWS, governance_flag tidak Bersih | 350 |
| Indikasi Salah Kamar | COUNTROWS, flag IN salah kamar | 133 |

---

## TAHAP 4 — ROW LEVEL SECURITY (RLS)

### 4 Role yang Dikonfigurasi

| Role | Filter DAX | Akses |
|------|-----------|-------|
| Executive_All | (tidak ada filter) | Semua 26 OPD |
| Dynamic_Controller | unit_key = USERNAME() | Otomatis per login |
| Unit_01_Head | unit_key = "UNIT_01" | Dinas Kesehatan saja |
| Unit_03_UnderAbsorbed | unit_key = "UNIT_03" | Dinas Pendidikan saja |

> Dynamic_Controller adalah yang paling powerful — satu role untuk semua 26 OPD, filter otomatis berdasarkan email login user di Power BI Service.

---

## TAHAP 5 — HALAMAN 1 — KONTROL ANGGARAN & SERAPAN

### Tujuan
Gambaran eksekutif serapan anggaran 26 OPD — siapa yang sesuai target, siapa yang idle.

### Slicer (3 filter interaktif, sync antar halaman)
| Slicer | Field | Style |
|--------|-------|-------|
| Tahun Anggaran | dim_date[year] | Tile |
| Kelompok Sektor | dim_unit[sector_group] | Dropdown |
| Jenis Belanja | dim_account[expense_class] | Dropdown |

### 5 KPI Card
| Card | Measure | Angka 2026 |
|------|---------|------------|
| Total Pagu Anggaran | Total Pagu Anggaran | Rp 2.84 T |
| Realisasi Tercatat (BKU) | Realisasi Tercatat (BKU) | Rp 2.24 T |
| Serapan Anggaran % | Serapan Anggaran % | 79.04% |
| Sisa Pagu Anggaran | Sisa Pagu Anggaran | Rp 595 M |
| Pertumbuhan YoY % | Pertumbuhan YoY % | -2.02% |

### Chart Kiri — Tren Pagu vs Realisasi Bulanan
- **Tipe:** Clustered Column Chart
- **X-axis:** dim_date[month_short] — Jan sampai Des
- **Y-axis:** Total Pagu Anggaran + Realisasi Tercatat (BKU)
- **Insight:** Pola serapan — apakah merata atau menumpuk di akhir tahun

### Chart Kanan — Ranking Serapan 26 OPD
- **Tipe:** Clustered Bar Chart
- **Y-axis:** dim_unit[unit_name] — 26 OPD
- **X-axis:** Serapan YTD %
- **Insight:** OPD mana yang serapannya rendah dan perlu perhatian

### Tabel Bawah — Status Kontrol per OPD
- **Kolom:** Nama Unit, Pagu, Realisasi BKU, Serapan YTD%, Status Kontrol, YoY%
- **Logic Status:**

| Status | Kondisi |
|--------|---------|
| Lampaui Pagu YTD | Serapan lebih dari 100% |
| Serapan Rendah (Idle) | Serapan kurang dari 78% |
| Sesuai Target | Serapan 78% sampai 100% |

---

## TAHAP 6 — HALAMAN 2 — REKONSILIASI BKU vs SP2D

### Tujuan
Exception-based dashboard — hanya menampilkan transaksi yang belum cocok antara BKU OPD dan pencairan SP2D Bank. Layar kosong berarti rekonsiliasi bersih.

### Slicer
3 slicer sama dengan Halaman 1 — sync otomatis.

### 5 KPI Card
| Card | Measure | Angka 2026 |
|------|---------|------------|
| Realisasi Tercatat (BKU) | Realisasi Tercatat (BKU) | Rp 2.24 T |
| Dana Cair Bank (SP2D) | Dana Cair Bank (SP2D) | Rp 2.22 T |
| Selisih Rekon Netto | Selisih Rekon Netto | Rp 20.45 M |
| Kasus Selisih Terbuka | Kasus Selisih Terbuka | 324 |
| Kasus Kritis lebih 30 Hari | Kasus Kritis (lebih 30 Hari) | 199 |

### Chart Kiri — Nilai Selisih per Penyebab
- **Tipe:** Clustered Bar Chart
- **Y-axis:** fact_financial_ledger[recon_status]
- **X-axis:** Nilai Selisih Terbuka
- **Filter visual:** Exclude Cocok (Matched)
- **Hasil:** 3 penyebab tampil — Beda Waktu, Salah Catat, Selisih Pajak

### Chart Kanan — Distribusi Umur Kasus Selisih
- **Tipe:** Clustered Column Chart
- **X-axis:** fact_financial_ledger[aging_bucket]
- **Y-axis:** Kasus Selisih Terbuka
- **Filter visual:** is_open_exception = Ya

| Aging Bucket | Kasus | Nilai |
|-------------|-------|-------|
| lebih dari 30 Hari (Kritis) | 199 | Rp 8.47 M |
| 8-30 Hari | 77 | Rp 2.82 M |
| 0-7 Hari | 48 | Rp 9.16 M |

### Tabel Tindak Lanjut
- **Filter visual:** is_open_exception = Ya
- **Kolom:** No SPM, Tgl BKU, Nama Unit, Status Rekon, Umur Kasus, Nominal BKU, Cair SP2D, Selisih Netto, Masalah, PIC
- **Fungsi:** Daftar kerja harian tim rekonsiliasi

---

## TAHAP 7 — HALAMAN 3 — AUDIT BELANJA & PAJAK

### Tujuan
Mendeteksi salah klasifikasi belanja 5.1 vs 5.2 dan selisih pajak yang berpotensi mempengaruhi laporan aset dan opini BPK.

### Slicer
3 slicer sama — sync otomatis.

### 5 KPI Card
| Card | Measure | Angka 2026 |
|------|---------|------------|
| Belanja Operasi (5.1) | Belanja Operasi (5.1) | Rp 1.79 T |
| Belanja Modal (5.2) | Belanja Modal (5.2) | Rp 455.15 M |
| Porsi Belanja Modal % | Porsi Belanja Modal % | 20.28% |
| Total Temuan Audit | Total Temuan Audit | 350 |
| Indikasi Salah Kamar (5.1/5.2) | Indikasi Salah Kamar (5.1/5.2) | 133 |

### Chart Kiri — Realisasi Belanja per Kelompok Sektor OPD
- **Tipe:** Stacked Bar Chart
- **Y-axis:** dim_unit[sector_group] — 3 kelompok sektor
- **Legend:** dim_account[expense_class] — 5.1 vs 5.2
- **X-axis:** Realisasi Tercatat (BKU)
- **Insight:** Komposisi belanja operasi vs modal per sektor

### Chart Kanan — Ringkasan Temuan Audit per Jenis Pelanggaran
- **Tipe:** Clustered Bar Chart
- **Y-axis:** fact_financial_ledger[governance_flag]
- **X-axis:** Total Transaksi
- **Filter visual:** Exclude Bersih

| Jenis Temuan | Jumlah | Penjelasan Singkat |
|-------------|--------|--------------------|
| Selisih Pembulatan Pajak | 217 | Pajak tercatat berbeda dari yang seharusnya |
| Di Bawah Kapitalisasi di 5.2 Modal | 79 | Aset kecil salah masuk ke Modal |
| Indikasi Aset Modal di 5.1 Operasi | 52 | Aset jangka panjang dicatat sebagai Operasi |
| Barang Serah Masyarakat di 5.2 Modal | 2 | Barang hibah salah dicatat sebagai aset Modal |

### Tabel Detail Temuan Audit
- **Filter visual:** governance_flag bukan Bersih
- **Kolom:** No SPM, Nama Unit OPD, Kode Rek, Klasifikasi Belanja, Uraian Transaksi, Realisasi (BKU), Pajak Seharusnya, Pajak Tercatat, Jenis Pelanggaran
- **Fungsi:** Bukti transaksi spesifik untuk tim audit dan inspektorat

---

## TAHAP 8 — UAT (USER ACCEPTANCE TESTING)

### Metode
Hitung angka ground truth langsung dari CSV menggunakan Python, lalu bandingkan satu per satu dengan angka di dashboard. Target selisih = Rp 0.

### Hasil UAT TA 2026 — Semua Verified

| Measure | Nilai CSV (Ground Truth) | Nilai Dashboard | Selisih |
|---------|--------------------------|-----------------|---------|
| Total Pagu Anggaran | 2,839,994,000,000 | Rp 2.84 T | Rp 0 |
| Realisasi BKU | 2,244,676,780,000 | Rp 2.24 T | Rp 0 |
| Serapan % | 79.04% | 79.04% | 0 |
| Dana Cair SP2D | 2,224,225,449,397 | Rp 2.22 T | Rp 0 |
| Selisih Rekon Netto | 20,451,330,603 | Rp 20.45 M | Rp 0 |
| Kasus Terbuka | 324 | 324 | 0 |
| Kasus Kritis | 199 | 199 | 0 |
| Belanja Operasi 5.1 | 1,789,524,560,000 | Rp 1.79 T | Rp 0 |
| Belanja Modal 5.2 | 455,152,220,000 | Rp 455.15 M | Rp 0 |
| Porsi Modal % | 20.28% | 20.28% | 0 |
| Total Temuan Audit | 350 | 350 | 0 |
| Indikasi Salah Kamar | 133 | 133 | 0 |

### Hasil Uji RLS Unit_01_Head

| Measure | Nilai | Status |
|---------|-------|--------|
| Pagu Anggaran | Rp 217.61 M | Verified |
| Realisasi BKU | Rp 179.48 M | Verified |
| Serapan % | 82.48% | Verified |
| OPD yang tampil | Dinas Kesehatan saja | Verified |

---

## RINGKASAN ALUR END-TO-END

```
TAHAP 1 — DATASET
  5 CSV deterministik (Seed=20261202)
  26,010 baris transaksi + 10,200 baris anggaran
        ↓
TAHAP 2 — ETL (Power Query)
  Extract  → Csv.Document + File.Contents
  Transform → Promote Headers + Set Data Types
  Load     → Semantic Model Import Mode
        ↓
TAHAP 3 — DATA MODEL
  Star Schema — 2 fact + 3 dim
  Relasi 1 ke banyak per kolom key
        ↓
TAHAP 4 — DAX MEASURES
  29 measure dalam 4 folder
  Format dinamis Rp T / M / Jt
        ↓
TAHAP 5 — RLS
  4 role — Executive, Dynamic, Unit_01, Unit_03
        ↓
TAHAP 6 — VISUALISASI (3 Halaman)
  Hal. 1 → Kontrol Anggaran & Serapan
  Hal. 2 → Rekonsiliasi BKU vs SP2D
  Hal. 3 → Audit Belanja & Pajak
        ↓
TAHAP 7 — UAT
  Verifikasi 12 angka kunci
  Semua selisih = Rp 0
  Uji RLS Unit_01_Head passed
        ↓
DASHBOARD SIAP PRESENTASI
```
