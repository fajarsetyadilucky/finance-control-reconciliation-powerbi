# Referensi Presentasi Dashboard BPKAD
## Finance Control & Reconciliation Dashboard — 26 OPD
*Dokumen ini untuk persiapan pribadi presenter — Tim Data Prudential Indonesia*

---

## CATATAN UNTUK AUDIENS PRUDENTIAL

Meskipun konteksnya keuangan daerah, semua konsep yang diterapkan di dashboard ini bersifat universal dan relevan di industri keuangan manapun termasuk asuransi:

| Konsep di Dashboard | Padanannya di Prudential |
|--------------------|--------------------------|
| Rekonsiliasi BKU vs SP2D | Rekonsiliasi premi vs pembayaran klaim |
| Exception monitoring 324 kasus | Claims exception / policy lapse tracking |
| Audit trail PIC & root cause | Claims handler accountability |
| RLS per OPD | Data access control per branch / agent |
| UAT selisih Rp 0 | Data quality validation sebelum go-live |

---

## GAMBARAN UMUM DASHBOARD

**Nama Project:** Finance Control Reconciliation Dashboard  
**Simulasi:** Rekonstruksi Tata Kelola Keuangan Daerah — 26 OPD (BPKAD)  
**Tahun Anggaran:** 2025 & 2026  
**Data:** 5 tabel CSV — 26,010 baris transaksi + 10,200 baris anggaran  

### Tujuan Dashboard
Dashboard ini dirancang untuk membantu BPKAD (Badan Pengelolaan Keuangan dan Aset Daerah) dalam:
1. **Memantau serapan anggaran** 26 OPD secara real-time
2. **Mendeteksi selisih rekonsiliasi** antara pencatatan BKU OPD dan pencairan SP2D Bank
3. **Mengidentifikasi temuan audit** — salah klasifikasi belanja dan selisih pajak
4. **Mengamankan akses data** — setiap OPD hanya bisa melihat datanya sendiri (RLS)

### Struktur Data (Star Schema)
```
dim_date (730 baris) ──┐
dim_unit (26 OPD)   ──┤── fact_financial_ledger (26,010 baris transaksi)
dim_account (18 rek)──┘── fact_budget_plan (10,200 baris anggaran)
```

---

## HALAMAN 1 — KONTROL ANGGARAN & SERAPAN

### Tujuan Halaman
Memberikan gambaran eksekutif tentang realisasi dan serapan anggaran seluruh 26 OPD dalam satu tampilan.

### Slicer (Filter Interaktif)
| Slicer | Pilihan | Fungsi |
|--------|---------|--------|
| Tahun Anggaran | 2025 / 2026 | Filter semua visual per tahun |
| Kelompok Sektor | Pelayanan Dasar / Infrastruktur & Ekonomi / Tata Kelola & Pemerintahan | Filter per kelompok OPD |
| Jenis Belanja | 5.1 Operasi / 5.2 Modal | Filter per klasifikasi belanja |

### 5 KPI Card (TA 2026)
| Card | Angka | Logika / Sumber Data |
|------|-------|----------------------|
| Total Pagu Anggaran | **Rp 2.84 T** | SUM dari `fact_budget_plan.approved_budget_idr` |
| Realisasi Tercatat (BKU) | **Rp 2.24 T** | SUM dari `fact_financial_ledger.gross_ledger_idr` |
| Serapan Anggaran % | **79.04%** | Realisasi BKU ÷ Total Pagu Anggaran |
| Sisa Pagu Anggaran | **Rp 595.32 M** | Total Pagu − Realisasi BKU |
| Pertumbuhan YoY % | **-2.02%** | (Realisasi 2026 − Realisasi 2025) ÷ Realisasi 2025 |

> **Kenapa serapan hanya 79.04%?** Karena data cut-off per November 2026 — bulan Desember belum masuk. Sisa 20.96% adalah anggaran yang belum terserap hingga cut-off.

### Chart Kiri — Tren Pagu vs Realisasi Bulanan
- **Jenis:** Clustered Column Chart
- **Sumbu X:** Bulan (Jan–Des)
- **Sumbu Y:** Total Pagu vs Realisasi BKU
- **Logika:** Menunjukkan pola serapan bulanan — apakah merata atau menumpuk di akhir tahun (fenomena "belanja akhir tahun")

### Chart Kanan — Ranking Serapan 26 OPD
- **Jenis:** Clustered Bar Chart
- **Sumbu Y:** Nama OPD (26 unit)
- **Sumbu X:** Serapan YTD %
- **Logika:** OPD diurutkan dari serapan tertinggi ke terendah — memudahkan identifikasi OPD dengan serapan rendah yang perlu perhatian

### Tabel Bawah — Status Kontrol per OPD
- **Kolom:** Nama Unit, Pagu, Realisasi BKU, Serapan YTD%, Status Kontrol, YoY%
- **Status Kontrol Logic:**
  - `Lampaui Pagu YTD` → serapan > 100%
  - `Serapan Rendah (Idle)` → serapan < 78%
  - `Sesuai Target` → serapan 78%–100%

---

## HALAMAN 2 — REKONSILIASI BKU vs SP2D

### Tujuan Halaman
Halaman ini adalah **exception-based dashboard** — hanya menampilkan transaksi yang **belum cocok** antara pencatatan BKU OPD dan pencairan SP2D Bank. Kalau kosong, artinya semua rekonsiliasi bersih.

> **Mengapa 2025 kosong?** TA 2025 semua transaksinya sudah cocok (Selisih = Rp 0). TA 2026 masih berjalan sehingga ada 324 kasus yang belum selesai.

### 4 KPI Card (TA 2026)
| Card | Angka | Logika / Sumber Data |
|------|-------|----------------------|
| Realisasi Tercatat (BKU) | **Rp 2.24 T** | SUM `gross_ledger_idr` |
| Dana Cair Bank (SP2D) | **Rp 2.22 T** | SUM `bank_settled_idr` |
| Selisih Rekon Netto | **Rp 20.45 M** | SUM `recon_variance_idr` — selisih BKU vs SP2D |
| Kasus Selisih Terbuka | **324** | COUNT transaksi dengan `is_open_exception = Ya` |
| Kasus Kritis (>30 Hari) | **199** | COUNT kasus terbuka dengan `aging_bucket = >30 Hari (Kritis)` |

> **Darimana selisih Rp 20.45 M?** Dari 3 penyebab: Beda waktu cutoff (Rp 17.29 M), Salah catat BKU OPD (Rp 3.16 M), dan Selisih pembulatan pajak (Rp 603).

### Rincian 324 Kasus Terbuka
| Status Rekon | Jumlah | Nilai Selisih |
|-------------|--------|---------------|
| Beda Waktu (Cutoff) | 63 | Rp 17.29 M |
| Salah Catat BKU OPD | 44 | Rp 3.16 M |
| Selisih Pembulatan Pajak | 217 | Rp 603 |
| **Total** | **324** | **Rp 20.45 M** |

### Chart Kiri — Nilai Selisih per Penyebab
- **Jenis:** Clustered Bar Chart
- **Filter:** Excludes `Cocok (Matched)` — hanya tampilkan yang bermasalah
- **Logika:** Menunjukkan penyebab terbesar selisih — Beda Waktu Cutoff mendominasi

### Chart Kanan — Distribusi Umur Kasus Selisih
- **Jenis:** Clustered Column Chart
- **Filter:** `is_open_exception = Ya`
- **Logika:** Semakin lama kasus tidak diselesaikan, semakin tinggi risikonya

| Kelompok Umur | Kasus | Nilai |
|--------------|-------|-------|
| >30 Hari (Kritis) | **199** | Rp 8.47 M |
| 8–30 Hari | **77** | Rp 2.82 M |
| 0–7 Hari | **48** | Rp 9.16 M |

### Tabel Tindak Lanjut
- **Filter:** Hanya `is_open_exception = Ya`
- **Kolom:** No SPM, Tanggal BKU, Nama Unit, Status Rekon, Umur Kasus, Nominal BKU, Cair SP2D, Selisih Netto, Masalah, PIC
- **Fungsi:** Daftar kerja harian untuk tim rekonsiliasi — siapa yang harus menindaklanjuti apa

---

## HALAMAN 3 — AUDIT BELANJA & PAJAK

### Tujuan Halaman
Mendeteksi **potensi salah klasifikasi belanja** (5.1 vs 5.2) dan **selisih pajak** yang dapat mempengaruhi laporan aset daerah dan opini BPK.

### 5 KPI Card (TA 2026)
| Card | Angka | Logika / Sumber Data |
|------|-------|----------------------|
| Belanja Operasi (5.1) | **Rp 1.79 T** | CALCULATE Realisasi BKU filter `expense_class = 5.1` |
| Belanja Modal (5.2) | **Rp 455.15 M** | CALCULATE Realisasi BKU filter `expense_class = 5.2` |
| Porsi Belanja Modal % | **20.28%** | Belanja Modal ÷ Total Realisasi BKU |
| Total Temuan Audit | **350** | COUNT transaksi `governance_flag ≠ Bersih` |
| Indikasi Salah Kamar | **133** | COUNT transaksi salah klasifikasi 5.1/5.2 |

### Chart Kiri — Realisasi Belanja per Kelompok Sektor OPD
- **Jenis:** Stacked Bar Chart
- **Sumbu Y:** Kelompok Sektor (3 kelompok)
- **Legend:** Klasifikasi Belanja (5.1 Operasi = cyan, 5.2 Modal = merah)
- **Logika:** Menunjukkan komposisi belanja tiap sektor — sektor mana yang dominan di Modal vs Operasi

### Chart Kanan — Ringkasan Temuan Audit per Jenis Pelanggaran
- **Jenis:** Clustered Bar Chart
- **Filter:** Excludes `Bersih` — hanya tampilkan temuan
- **Logika:** 4 jenis temuan yang terdeteksi:

| Jenis Temuan | Jumlah | Penjelasan |
|-------------|--------|------------|
| Selisih Pembulatan Pajak | **217** | Pajak yang dicatat berbeda dengan yang seharusnya (selisih kecil akibat pembulatan) |
| Di Bawah Kapitalisasi di 5.2 Modal | **79** | Aset kecil di bawah batas kapitalisasi dicatat sebagai modal — seharusnya operasi |
| Indikasi Aset Modal di 5.1 Operasi | **52** | Pembelian aset jangka panjang dicatat sebagai operasi — berisiko salah laporan aset |
| Barang Serah Masyarakat di 5.2 Modal | **2** | Barang hibah ke masyarakat dicatat sebagai aset modal |

### Tabel Detail Temuan Audit
- **Filter:** `governance_flag ≠ Bersih`
- **Kolom:** No SPM, Nama Unit OPD, Kode Rek, Klasifikasi Belanja, Uraian Transaksi, Realisasi (BKU), Pajak Seharusnya, Pajak Tercatat, Jenis Pelanggaran
- **Fungsi:** Bukti transaksi spesifik untuk tim audit dan inspektorat

---

## ROW LEVEL SECURITY (RLS)

### Apa itu RLS?
Fitur keamanan yang membatasi data yang bisa dilihat berdasarkan role/jabatan pengguna. Kepala OPD hanya bisa melihat data unitnya sendiri.

### 4 Role yang Dikonfigurasi
| Role | Untuk Siapa | Akses Data |
|------|-------------|------------|
| `Executive_All` | Kepala BPKAD / Sekda | Semua 26 OPD tanpa batasan |
| `Dynamic_Controller` | Semua Kepala OPD | Otomatis filter per unit sesuai login — 1 role untuk 26 OPD |
| `Unit_01_Head` | Kepala Dinas Kesehatan | Hanya Dinas Kesehatan (Pagu Rp 217.61 M, Realisasi Rp 179.48 M) |
| `Unit_03_UnderAbsorbed` | Kepala Dinas Pendidikan | Hanya Dinas Pendidikan (Serapan rendah 58.95%) |

### Hasil Uji RLS Unit_01_Head (Sudah Diverifikasi)
- Pagu: **Rp 217.61 M** ✅
- Realisasi: **Rp 179.48 M** ✅
- Serapan: **82.48%** ✅
- Hanya 1 OPD muncul di tabel dan chart ✅

---

## ANGKA KUNCI UNTUK HAFALAN

### TA 2026 (Angka yang Sering Ditanya)
```
Pagu Anggaran Total    : Rp 2.84 T (2,839,994,000,000)
Realisasi BKU          : Rp 2.24 T (2,244,676,780,000)
Serapan                : 79.04%
Selisih Rekon          : Rp 20.45 M (20,451,330,603)
Kasus Terbuka          : 324 kasus
Kasus Kritis >30 Hari  : 199 kasus
Belanja Operasi 5.1    : Rp 1.79 T
Belanja Modal 5.2      : Rp 455.15 M
Porsi Modal            : 20.28%
Total Temuan Audit     : 350 transaksi
Indikasi Salah Kamar   : 133 transaksi
```

### TA 2025 (Pembanding)
```
Pagu Anggaran Total    : Rp 2.65 T
Realisasi BKU          : Rp 2.31 T
Serapan                : 87.12%
Selisih Rekon          : Rp 0 (semua bersih)
```

---

## ALUR PRESENTASI YANG DISARANKAN (40 Menit)

| Waktu | Aktivitas |
|-------|-----------|
| 0–3 menit | Perkenalan singkat + konteks project (simulasi BPKAD 26 OPD) |
| 3–8 menit | Jelaskan struktur data — Star Schema, 5 tabel, 26.010 baris |
| 8–18 menit | Demo Halaman 1 — tunjukkan slicer, card, chart, interaksi filter |
| 18–28 menit | Demo Halaman 2 — jelaskan konsep exception-based, tunjukkan 2025 vs 2026 |
| 28–36 menit | Demo Halaman 3 — jelaskan 5.1 vs 5.2, temuan audit |
| 36–40 menit | Demo RLS — View as Unit_01_Head, jelaskan keamanan data |

---

## ETL PIPELINE — POWER QUERY (LIGHTWEIGHT ETL)

### Apa itu ETL di Project Ini?

ETL = Extract, Transform, Load. Di project ini ETL dilakukan menggunakan **Power Query** yang built-in di Power BI — ringan namun fungsional untuk data skala simulasi.

> *"ETL-nya bersifat lightweight karena data sudah dalam format CSV yang bersih. Proses transformasinya saya lakukan di Power Query — load CSV, promote headers, set data type per kolom, lalu hasilnya masuk ke Semantic Model sebagai tabel dimensi dan fakta dalam Star Schema."*

### Extract — Ambil Data dari Sumber

- **Sumber:** 5 file CSV lokal
- **Tool:** Power Query menggunakan M Language
- **Fungsi yang dipakai:** `Csv.Document(File.Contents("...path..."))`
- **5 file yang di-load:**

| File | Baris | Keterangan |
|------|-------|------------|
| `dim_date.csv` | 730 | Kalender 2025–2026 |
| `dim_unit.csv` | 26 | Master 26 OPD |
| `dim_account.csv` | 18 | Kode rekening belanja |
| `fact_budget_plan.csv` | 10,200 | Rencana anggaran |
| `fact_financial_ledger.csv` | 26,010 | Transaksi realisasi |

### Transform — Bersihkan dan Bentuk Data

| Langkah | Detail |
|---------|--------|
| Promote Headers | Baris pertama CSV dijadikan nama kolom |
| Set Data Types | date_key → Date, approved_budget_idr → Int64, unit_key → Text |
| Locale | Format angka pakai "en-US" untuk konsistensi parsing desimal dan tanggal |

Tidak ada transformasi kompleks karena data sudah bersih — ini by design untuk simulasi.

### Load — Masukkan ke Model

- Hasil transformasi dimuat ke **Semantic Model** Power BI
- Relasi antar tabel dibangun membentuk **Star Schema**
- Mode: **Import** — data di-cache ke dalam model untuk performa query optimal

### Diagram Alur ETL
```
CSV (5 file)
    ↓ Extract — Csv.Document + File.Contents
Power Query
    ↓ Transform — Promote Headers + Set Data Types
Semantic Model (Star Schema)
    ↓ Load — Import Mode
DAX Measures (29 measure)
    ↓
Power BI Report (3 halaman + RLS)
```

---

## PERTANYAAN TEKNIS ETL YANG MUNGKIN DITANYA

### Q: Kenapa tidak pakai ETL tool seperti dbt, Talend, atau Azure Data Factory?

> *"Scope project ini adalah simulasi portfolio BI Developer — fokusnya di data modeling, DAX, dan visualisasi. Di environment production, pipeline ETL idealnya dipisah menggunakan dedicated tool seperti dbt untuk transformasi atau Azure Data Factory untuk orchestration, lalu hasilnya dimuat ke Power BI via DirectQuery atau Dataflow. Itulah yang akan saya terapkan kalau project ini di-scale ke production."*

### Q: Apakah kamu bisa ETL dengan Python atau SQL?

> *"Ya — untuk verifikasi UAT di project ini saya menggunakan Python langsung untuk menghitung angka kontrol dari CSV dan memastikan selisih Rp 0. Untuk SQL, saya familiar dengan query agregasi, join, dan filter yang menjadi dasar logika DAX yang saya tulis di project ini."*

### Q: Apa limitasi ETL dengan Power Query?

> *"Power Query cocok untuk data skala kecil-menengah dengan sumber yang stabil. Limitasinya: tidak ada versioning, tidak ada logging error otomatis, dan refresh bergantung pada Power BI Desktop atau Service. Untuk data skala besar atau pipeline yang kompleks, sebaiknya pakai dedicated ETL tool dengan scheduling dan monitoring yang lebih robust."*

### Q: Apa itu Import Mode vs DirectQuery?

> *"Import Mode artinya data di-snapshot dan disimpan di dalam model Power BI — query cepat tapi data tidak real-time. DirectQuery artinya setiap visual langsung query ke sumber data — data selalu fresh tapi performa bergantung pada database sumber. Untuk simulasi ini saya pakai Import Mode karena datanya statis dan prioritasnya performa."*

---

### Q: Bagaimana UAT selisih bisa Rp 0?

**Jawaban singkat:** Data dibangkitkan deterministik dengan seed tetap, lalu semua angka diverifikasi manual dengan menghitung langsung dari CSV mentah sebelum dashboard dipublish.

**Penjelasan teknisnya:** Data CSV dibuat dengan Seed=20261202 — setiap kali di-generate ulang hasilnya selalu sama persis. Setelah data ada, saya buat file UAT Control Summary berisi angka kontrol yang dihitung langsung dari CSV menggunakan Python. Lalu angka di dashboard harus cocok dengan angka kontrol itu.

Contoh konkret:
```
CSV mentah  → SUM(gross_ledger_idr) 2026 = 2,244,676,780,000
Dashboard   → Card "Realisasi BKU"       = Rp 2.24 T
Selisih     = 0 ✅
```

> *"Saya hitung dulu angka ground truth langsung dari CSV menggunakan Python, lalu bandingkan dengan output dashboard. Target selisih Rp 0 — kalau ada perbedaan berarti ada kesalahan di DAX atau relasi model."*

---

### Q: Logika 324 kasus terdeteksi otomatis bagaimana?

**Jawaban singkat:** Ada kolom `is_open_exception` di data yang diisi berdasarkan kombinasi kondisi — dashboard hanya menghitung dan memfilter kolom itu.

**Logika di level data:** Setiap transaksi di fact_financial_ledger punya kolom-kolom berikut yang saling berkaitan:

| Kolom | Isi | Logika Pengisian |
|-------|-----|-----------------|
| `recon_status` | Cocok / Beda Waktu / Salah Catat / Selisih Pajak | Perbandingan BKU vs SP2D |
| `recon_variance_idr` | Selisih nominal | gross_ledger_idr minus bank_settled_idr |
| `is_open_exception` | Ya / Tidak | Ya jika recon_status bukan Cocok (Matched) |
| `aging_days` | Jumlah hari | Selisih antara date_key dan tanggal cut-off |
| `aging_bucket` | 0-7 / 8-30 / lebih dari 30 Hari | Kategorisasi dari aging_days |

DAX di dashboard hanya melakukan:
```
Kasus Selisih Terbuka =
CALCULATE(
    COUNTROWS(fact_financial_ledger),
    fact_financial_ledger[is_open_exception] = "Ya"
)
```

> *"Deteksi otomatis bekerja di level data — setiap transaksi sudah punya flag is_open_exception yang diisi berdasarkan perbandingan BKU vs SP2D. Dashboard tinggal menghitung dan memfilter flag itu. Pendekatan ini scalable — kalau datanya 1 juta baris pun logikanya tetap sama."*

---

### Q: Untuk apa PIC dan root cause di tabel?

**Jawaban singkat:** Mengubah dashboard dari sekadar monitoring menjadi action-oriented tool — tim langsung tahu siapa yang bertanggung jawab dan apa yang harus diperbaiki.

**PIC** = nama/unit yang bertanggung jawab menyelesaikan kasus selisih.
**Root Cause** = penyebab teknis, contoh: "Beda pembulatan desimal antara Excel OPD dan sistem bank" atau "Transaksi dicatat BKU bulan ini tapi SP2D cair bulan depan."

Tanpa PIC dan root cause, dashboard hanya bilang "ada 324 masalah." Dengan PIC dan root cause, tim rekonsiliasi langsung tahu siapa yang dihubungi dan apa yang diperbaiki — tidak perlu investigasi manual.

> *"Di konteks asuransi, ini seperti claims exception report — bukan hanya tahu ada klaim bermasalah, tapi langsung tahu siapa handler-nya dan kenapa macet. Itulah bedanya dashboard operasional dengan dashboard eksekutif biasa."*

---

## PERTANYAAN YANG MUNGKIN DITANYA

**Q: Datanya dari mana?**
> Data simulasi yang dibangkitkan secara deterministik (Seed=20261202) merepresentasikan kondisi nyata keuangan daerah. Strukturnya mengacu pada format laporan BPKAD dan standar akuntansi pemerintah (Permendagri).

**Q: Kenapa serapan 2026 lebih rendah dari 2025?**
> Data 2026 cut-off November — bulan Desember belum masuk. Kalau disetahunkan, trennya konsisten. TA 2025 sudah penuh 12 bulan sehingga serapannya lebih tinggi (87.12%).

**Q: Apa bedanya BKU dan SP2D?**
> BKU (Buku Kas Umum) adalah pencatatan di sisi OPD. SP2D (Surat Perintah Pencairan Dana) adalah bukti pencairan dari bank/RKUD. Keduanya harus cocok — kalau berbeda, ada selisih yang harus diinvestigasi.

**Q: Kenapa ada 324 kasus selisih?**
> Penyebab utama: 63 kasus beda waktu (transaksi sudah dicatat BKU tapi SP2D belum cair di periode yang sama), 44 kasus salah catat, 217 kasus selisih pembulatan pajak. Ini normal dalam proses rekonsiliasi bulanan — yang penting ditindaklanjuti sebelum tutup buku.

**Q: Apa itu RLS dan kenapa penting?**
> Row Level Security memastikan setiap Kepala OPD hanya bisa melihat data unitnya — bukan data OPD lain. Ini krusial untuk kepatuhan tata kelola dan kerahasiaan data keuangan daerah.

**Q: Tools apa yang dipakai?**
> Power BI Desktop (PBIP format), DAX untuk 29 measure, data CSV, RLS dikonfigurasi di Semantic Model (.tmdl). Star Schema dirancang untuk performa query yang optimal.
