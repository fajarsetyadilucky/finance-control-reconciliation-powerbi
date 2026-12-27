# Ringkasan Kontrol Angka UAT — Dashboard BPKAD & 26 OPD

Dibangkitkan secara deterministik (Seed=20261202, Cut-off YTD=2026-11-30).
Cocokkan seluruh angka Card & Tabel Power BI dengan angka kontrol di bawah ini (Target Selisih = **Rp 0**).

## 1. Jumlah Baris Star Schema
- `dim_date.csv`: **730** baris
- `dim_unit.csv`: **26** baris (26 OPD)
- `dim_account.csv`: **18** baris (11 Belanja Operasi + 7 Belanja Modal)
- `fact_budget_plan.csv`: **10,200** baris
- `fact_financial_ledger.csv`: **26,010** baris

## 2. Total Kontrol Eksekutif Tahunan (Rp)
| Tahun Anggaran | Total Pagu Anggaran (Rp) | Realisasi Tercatat BKU (Rp) | Serapan % | Dana Cair SP2D Bank (Rp) | Selisih Rekon Netto (Rp) |
| :---: | ---: | ---: | ---: | ---: | ---: |
| **2025** | 2,649,990,000,000 | 2,308,618,190,000 | 87.12% | 2,308,618,190,000 | 0 |
| **2026** | 2,839,994,000,000 | 2,244,676,780,000 | 79.04% | 2,224,225,449,397 | 20,451,330,603 |
| **2025+2026** | 5,489,984,000,000 | 4,553,294,970,000 | 82.94% | 4,532,843,639,397 | 20,451,330,603 |

## 3. Rincian Status Rekonsiliasi TA 2026
| Status Rekon | Jumlah Transaksi | Selisih Netto (Rp) |
| :--- | ---: | ---: |
| Beda Waktu (Cutoff) | 63 | 17,293,430,000 |
| Cocok (Matched) | 12,196 | 0 |
| Salah Catat BKU OPD | 44 | 3,157,900,000 |
| Selisih Pembulatan Pajak | 217 | 603 |

## 4. Rincian Umur Selisih Terbuka (`is_open_exception = Ya`)
| Kelompok Umur | Jumlah Kasus | Nilai Selisih Terbuka (Rp) |
| :--- | ---: | ---: |
| 0-7 Hari | 48 | 9,163,359,995 |
| 8-30 Hari | 77 | 2,818,189,965 |
| >30 Hari (Kritis) | 199 | 8,469,780,643 |

## 5. Temuan Audit Belanja (5.1 Operasi vs 5.2 Modal) & Pajak TA 2026
| Flag Audit | Jumlah Transaksi |
| :--- | ---: |
| Barang Serah Masyarakat di 5.2 Modal | 2 |
| Bersih | 12,170 |
| Di Bawah Kapitalisasi di 5.2 Modal | 79 |
| Indikasi Aset Modal di 5.1 Operasi | 52 |
| Selisih Pembulatan Pajak | 217 |

## 6. Sampel Uji RLS per OPD (`View As Role` — TA 2026)
| Kode OPD | Pagu Anggaran 2026 (Rp) | Realisasi BKU 2026 (Rp) | Serapan % | Selisih Rekon (Rp) |
| :--- | ---: | ---: | ---: | ---: |
| **UNIT_01** | 217,611,000,000 | 179,482,760,000 | 82.48% | 4,915,780,044 |
| **UNIT_03** | 272,036,000,000 | 160,373,260,000 | 58.95% | 251,060,059 |
| **UNIT_05** | 152,324,000,000 | 130,321,690,000 | 85.56% | 644,089,891 |
| **UNIT_08** | 91,413,000,000 | 81,881,760,000 | 89.57% | 225,509,864 |
| **UNIT_25** | 87,049,000,000 | 76,969,390,000 | 88.42% | 504,780,064 |