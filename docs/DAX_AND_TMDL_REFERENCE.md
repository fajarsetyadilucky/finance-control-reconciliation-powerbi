# DAX & TMDL Reference
## Finance Control & Reconciliation Dashboard
*Referensi teknis lengkap — 29 Measure DAX + Semantic Model + RLS*

---

## APA ITU TMDL?

TMDL (Tabular Model Definition Language) adalah format teks untuk mendefinisikan Semantic Model Power BI — tabel, kolom, measure DAX, relasi, dan RLS semuanya tersimpan di file `.tmdl`. Format ini hanya tersedia di Power BI Project (.pbip) — bukan .pbix.

Keunggulan TMDL dibanding .pbix:
- Bisa dibuka dan diedit dengan text editor
- Bisa di-version control dengan Git
- Bisa di-review per baris seperti code review
- Lebih transparan — tidak ada yang tersembunyi di binary

---

## STRUKTUR FILE TMDL PROJECT INI

```
Finance_Control_Reconciliation.SemanticModel/
  definition/
    model.tmdl              ← konfigurasi model global
    relationships.tmdl      ← semua relasi antar tabel
    tables/
      dim_date.tmdl         ← dimensi kalender
      dim_unit.tmdl         ← dimensi OPD
      dim_account.tmdl      ← dimensi rekening
      fact_budget_plan.tmdl ← fakta anggaran + measure folder 01-02
      fact_financial_ledger.tmdl ← fakta transaksi + measure folder 03-04
    roles/
      Executive_All.tmdl
      Dynamic_Controller.tmdl
      Unit_01_Head.tmdl
      Unit_03_UnderAbsorbed.tmdl
```

---

## POWER QUERY (ETL) — fact_financial_ledger

Ini script M Language yang ada di dalam file TMDL — ini yang menjalankan proses Extract dan Transform:

```
let
  Source = Csv.Document(
    File.Contents("...fact_financial_ledger.csv"),
    [Delimiter = ",", Columns = 20, QuoteStyle = QuoteStyle.Csv]
  ),
  #"Promoted headers" = Table.PromoteHeaders(
    Source, [PromoteAllScalars = true]
  ),
  #"Changed column type" = Table.TransformColumnTypes(
    #"Promoted headers", {
      {"tx_id",              type text},
      {"voucher_no",         type text},
      {"date_key",           type date},
      {"bank_settlement_date", type date},
      {"unit_key",           type text},
      {"account_key",        type text},
      {"tx_description",     type text},
      {"gross_ledger_idr",   Int64.Type},
      {"bank_settled_idr",   Int64.Type},
      {"recon_variance_idr", Int64.Type},
      {"is_open_exception",  type text},
      {"aging_days",         Int64.Type},
      {"aging_bucket",       type text},
      {"governance_flag",    type text},
      {"pic_owner",          type text}
    }, "en-US")
in
  #"Changed column type"
```

> Langkah 1 — Csv.Document: baca file CSV. Langkah 2 — PromoteHeaders: baris pertama jadi nama kolom. Langkah 3 — TransformColumnTypes: set tipe data eksplisit per kolom dengan locale en-US untuk konsistensi parsing angka dan tanggal.

---

## FORMAT STRING DINAMIS (Rp T / M / Jt)

Semua measure rupiah besar menggunakan formatStringDefinition dinamis — bukan format statis. Ini yang membuat tampilan otomatis menyesuaikan skala nilai:

```
VAR _v = ABS ( SELECTEDMEASURE () )
RETURN
    SWITCH (
        TRUE (),
        _v >= 1000000000000, "Rp #,0,,,,.00 T",
        _v >= 1000000000,    "Rp #,0,,,.00 M",
        _v >= 1000000,       "Rp #,0,,.00 Jt",
        "Rp #,0"
    )
```

| Nilai | Tampil |
|-------|--------|
| 2,244,676,780,000 | Rp 2.24 T |
| 455,152,220,000 | Rp 455.15 M |
| 20,451,330,603 | Rp 20.45 M |
| 985,360 | Rp 985.36 Jt |

> Kenapa pakai VAR dan SELECTEDMEASURE? Karena ini dipakai sebagai formatStringDefinition — SELECTEDMEASURE() merujuk ke nilai measure yang sedang diformat. VAR dipakai agar nilai ABS hanya dihitung sekali, tidak dua kali.

---

## FOLDER 01 — ANGGARAN & REALISASI

### Total Pagu Anggaran
```
Total Pagu Anggaran =
SUM ( fact_budget_plan[approved_budget_idr] )
```
> Menjumlahkan seluruh anggaran yang disetujui dari tabel fact_budget_plan. Filter slicer tahun dan OPD bekerja otomatis melalui relasi ke dim_date dan dim_unit.

### Realisasi Tercatat (BKU)
```
Realisasi Tercatat (BKU) =
SUM ( fact_financial_ledger[gross_ledger_idr] )
```
> Nilai transaksi yang tercatat di Buku Kas Umum OPD. Ini sumber kebenaran sisi OPD.

### Serapan Anggaran %
```
Serapan Anggaran % =
DIVIDE ( [Realisasi Tercatat (BKU)], [Total Pagu Anggaran], 0 )
```
> DIVIDE dipakai — bukan pembagian biasa — agar tidak error saat Pagu = 0. Argumen ketiga (0) adalah nilai default jika pembagi nol.

### Sisa Pagu Anggaran
```
Sisa Pagu Anggaran =
[Total Pagu Anggaran] - [Realisasi Tercatat (BKU)]
```

### Serapan YTD %
```
Serapan YTD % =
DIVIDE ( [Realisasi Tercatat (BKU)], [Pagu YTD (Jan-Nov)], 0 )
```

### Pagu YTD (Jan-Nov)
```
Pagu YTD (Jan-Nov) =
CALCULATE ( [Total Pagu Anggaran], dim_date[is_ytd_closed] = 1 )
```
> CALCULATE mengubah konteks filter — hanya hitung pagu untuk bulan yang sudah tutup (is_ytd_closed = 1). Ini untuk perbandingan serapan yang adil terhadap periode berjalan.

### Status Kontrol Unit
```
Status Kontrol Unit =
VAR _abs = [Serapan YTD %]
RETURN
    SWITCH (
        TRUE (),
        ISBLANK ( [Total Pagu Anggaran] ), BLANK (),
        _abs > 1.00, "Lampaui Pagu YTD",
        _abs < 0.78, "Serapan Rendah (Idle)",
        "Sesuai Target"
    )
```
> VAR dipakai agar [Serapan YTD %] hanya dievaluasi sekali. SWITCH(TRUE()) adalah pola DAX untuk multiple IF — lebih bersih dan efisien dari IF bersarang.

### Pertumbuhan YoY %
```
Pertumbuhan YoY % =
VAR _ly = [Realisasi Tahun Lalu]
RETURN
    DIVIDE ( [Realisasi Tercatat (BKU)] - _ly, _ly )
```

### Realisasi Tahun Lalu
```
Realisasi Tahun Lalu =
CALCULATE (
    [Realisasi Tercatat (BKU)],
    SAMEPERIODLASTYEAR ( dim_date[date_key] )
)
```
> SAMEPERIODLASTYEAR adalah fungsi Time Intelligence — otomatis geser konteks waktu mundur 1 tahun. Membutuhkan tabel kalender (dim_date) yang bertanda sebagai Date Table.

---

## FOLDER 03 — REKONSILIASI KAS & SP2D

### Dana Cair Bank (SP2D)
```
Dana Cair Bank (SP2D) =
SUM ( fact_financial_ledger[bank_settled_idr] )
```
> Nilai yang benar-benar cair di rekening bank daerah (RKUD). Dibandingkan dengan BKU untuk deteksi selisih.

### Selisih Rekon Netto
```
Selisih Rekon Netto =
SUM ( fact_financial_ledger[recon_variance_idr] )
```
> recon_variance_idr = gross_ledger_idr - bank_settled_idr. Sudah dihitung di level data — DAX hanya menjumlahkan.

### Kasus Selisih Terbuka
```
Kasus Selisih Terbuka =
VAR _hasil = CALCULATE (
    COUNTROWS ( fact_financial_ledger ),
    fact_financial_ledger[is_open_exception] = "Ya"
)
RETURN IF ( ISBLANK ( _hasil ), 0, _hasil )
```
> VAR + IF ISBLANK dipakai agar card menampilkan 0 (bukan tanda hubung) saat tidak ada kasus — seperti TA 2025 yang sudah bersih. Tanpa ini card akan tampil kosong yang membingungkan user.

### Kasus Kritis (lebih dari 30 Hari)
```
Kasus Kritis (>30 Hari) =
VAR _hasil = CALCULATE (
    [Kasus Selisih Terbuka],
    fact_financial_ledger[aging_bucket] = ">30 Hari (Kritis)"
)
RETURN IF ( ISBLANK ( _hasil ), 0, _hasil )
```
> Measure ini memanggil measure lain [Kasus Selisih Terbuka] di dalam CALCULATE — ini disebut measure chaining. Filter aging_bucket ditambahkan di atas filter is_open_exception yang sudah ada di measure induknya.

### Tingkat Kecocokan Rekon %
```
Tingkat Kecocokan Rekon % =
DIVIDE (
    CALCULATE (
        [Total Transaksi],
        fact_financial_ledger[recon_status] = "Cocok (Matched)"
    ),
    [Total Transaksi],
    0
)
```

---

## FOLDER 04 — AUDIT PAJAK & BELANJA

### Belanja Operasi (5.1)
```
Belanja Operasi (5.1) =
CALCULATE (
    [Realisasi Tercatat (BKU)],
    dim_account[expense_class] = "5.1 - Belanja Operasi"
)
```
> CALCULATE dengan filter dari tabel dimensi (dim_account) — bukan dari tabel fakta. Ini best practice DAX karena filter mengalir melalui relasi, lebih efisien dari filter langsung di tabel fakta.

### Belanja Modal (5.2)
```
Belanja Modal (5.2) =
CALCULATE (
    [Realisasi Tercatat (BKU)],
    dim_account[expense_class] = "5.2 - Belanja Modal"
)
```

### Porsi Belanja Modal %
```
Porsi Belanja Modal % =
DIVIDE ( [Belanja Modal (5.2)], [Realisasi Tercatat (BKU)], 0 )
```

### Total Temuan Audit
```
Total Temuan Audit =
CALCULATE (
    COUNTROWS ( fact_financial_ledger ),
    fact_financial_ledger[governance_flag] <> "Bersih"
)
```
> Operator <> (tidak sama dengan) untuk exclude semua transaksi bersih. Hanya transaksi dengan flag pelanggaran yang dihitung.

### Indikasi Salah Kamar (5.1/5.2)
```
Indikasi Salah Kamar (5.1/5.2) =
CALCULATE (
    COUNTROWS ( fact_financial_ledger ),
    fact_financial_ledger[governance_flag] IN {
        "Indikasi Aset Modal di 5.1 Operasi",
        "Di Bawah Kapitalisasi di 5.2 Modal",
        "Barang Serah Masyarakat di 5.2 Modal"
    }
)
```
> Operator IN dengan set nilai — lebih bersih dari OR berantai. Hanya menghitung 3 jenis pelanggaran klasifikasi belanja, tidak termasuk Selisih Pembulatan Pajak.

---

## RLS — ROW LEVEL SECURITY (TMDL)

### Unit_01_Head — Filter Statis
```
role Unit_01_Head
    modelPermission: read

    tablePermission dim_unit =
        [unit_key] == "UNIT_01"
```
> Filter diterapkan di tabel dim_unit. Karena semua tabel fakta berelasi ke dim_unit, filter ini otomatis merambat ke fact_financial_ledger dan fact_budget_plan. User hanya bisa melihat data UNIT_01 (Dinas Kesehatan).

### Dynamic_Controller — Filter Dinamis
```
role Dynamic_Controller
    modelPermission: read

    tablePermission dim_unit =
        [rls_email] = USERPRINCIPALNAME()
```
> USERPRINCIPALNAME() mengembalikan email login user saat ini di Power BI Service. Filter otomatis cocokkan email dengan kolom rls_email di dim_unit. Satu role ini berlaku untuk semua 26 OPD — tidak perlu buat 26 role terpisah.

### Executive_All — Tanpa Filter
```
role Executive_All
    modelPermission: read
```
> Tidak ada tablePermission — user dengan role ini bisa melihat semua data tanpa batasan.

---

## RINGKASAN 29 MEASURE

| No | Measure | Folder | Fungsi DAX Utama |
|----|---------|--------|-----------------|
| 1 | Total Pagu Anggaran | 01 | SUM |
| 2 | Realisasi Tercatat (BKU) | 03 | SUM |
| 3 | Serapan Anggaran % | 01 | DIVIDE |
| 4 | Sisa Pagu Anggaran | 01 | Pengurangan measure |
| 5 | Pagu YTD (Jan-Nov) | 01 | CALCULATE + filter kolom |
| 6 | Serapan YTD % | 01 | DIVIDE |
| 7 | Selisih vs Pagu YTD | 01 | Pengurangan measure |
| 8 | Deviasi Pagu % | 01 | DIVIDE |
| 9 | Status Kontrol Unit | 01 | VAR + SWITCH(TRUE()) |
| 10 | Realisasi Tahun Lalu | 02 | CALCULATE + SAMEPERIODLASTYEAR |
| 11 | Pertumbuhan YoY % | 02 | VAR + DIVIDE |
| 12 | Pertumbuhan MoM % | 02 | CALCULATE + DATEADD |
| 13 | Kumulatif Realisasi YTD | 02 | TOTALYTD |
| 14 | Dana Cair Bank (SP2D) | 03 | SUM |
| 15 | Selisih Rekon Netto | 03 | SUM |
| 16 | Realisasi Netto (Setelah Pajak) | 03 | SUM |
| 17 | Total Transaksi | 03 | COUNTROWS |
| 18 | Kasus Selisih Terbuka | 03 | VAR + CALCULATE + COUNTROWS + IF ISBLANK |
| 19 | Nilai Selisih Terbuka | 03 | CALCULATE + filter kolom |
| 20 | Kasus Kritis (lebih 30 Hari) | 03 | VAR + CALCULATE measure + IF ISBLANK |
| 21 | Tingkat Kecocokan Rekon % | 03 | DIVIDE + CALCULATE |
| 22 | Total Pajak Tercatat | 04 | SUM |
| 23 | Total Pajak Seharusnya | 04 | SUM |
| 24 | Selisih Pajak | 04 | Pengurangan measure |
| 25 | Belanja Operasi (5.1) | 04 | CALCULATE + filter dimensi |
| 26 | Belanja Modal (5.2) | 04 | CALCULATE + filter dimensi |
| 27 | Porsi Belanja Modal % | 04 | DIVIDE |
| 28 | Total Temuan Audit | 04 | CALCULATE + COUNTROWS + operator tidak sama |
| 29 | Indikasi Salah Kamar (5.1/5.2) | 04 | CALCULATE + COUNTROWS + IN set |

---

## POLA DAX YANG DIPAKAI DI PROJECT INI

| Pola | Contoh Measure | Kapan Dipakai |
|------|---------------|---------------|
| SUM sederhana | Realisasi Tercatat (BKU) | Agregasi kolom numerik |
| DIVIDE aman | Serapan Anggaran % | Pembagian — hindari error divide by zero |
| CALCULATE + filter kolom | Kasus Selisih Terbuka | Filter subset data dalam konteks yang ada |
| CALCULATE + filter dimensi | Belanja Operasi (5.1) | Filter via relasi ke tabel dimensi — lebih efisien |
| VAR + SWITCH(TRUE()) | Status Kontrol Unit | Multiple kondisi — lebih bersih dari IF bersarang |
| VAR + IF ISBLANK | Kasus Selisih Terbuka | Tampilkan 0 bukan blank saat tidak ada data |
| SAMEPERIODLASTYEAR | Realisasi Tahun Lalu | Time Intelligence — geser konteks waktu |
| Measure chaining | Kasus Kritis lebih 30 Hari | Panggil measure lain di dalam CALCULATE |
| IN set | Indikasi Salah Kamar | Filter multiple nilai — lebih bersih dari OR |
| USERPRINCIPALNAME() | Dynamic_Controller RLS | Filter dinamis berdasarkan login user |
