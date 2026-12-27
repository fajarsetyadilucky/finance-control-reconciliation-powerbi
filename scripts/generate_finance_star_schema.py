"""
Generator Dataset Simulasi Keuangan BPKAD & 26 OPD (Star Schema - Bahasa Indonesia).

Menghasilkan 5 tabel Star Schema CSV yang mensimulasikan 26 OPD selama 24 bulan
(TA 2025 - TA 2026) pada skala ~Rp 2,84 Triliun/tahun, lengkap dengan ringkasan
kontrol Ground-Truth UAT di docs/UAT_CONTROL_SUMMARY.md (Target Selisih = Rp 0).
"""

from __future__ import annotations

import csv
import datetime as dt
import random
from collections import defaultdict
from pathlib import Path

SEED = 20261202
BASE_DIR = Path(r"D:\BOOTCAMP BUSSINESS INTELEGENCE & DATA ANALYST\project\portfolio BI Developer")
DATA_DIR = BASE_DIR / "data"
DOCS_DIR = BASE_DIR / "docs"

AS_OF_DATE = dt.date(2026, 11, 30)  # Cut-off tutup buku YTD Nov 2026

BULAN_FULL_ID = {
    1: "Januari", 2: "Februari", 3: "Maret", 4: "April",
    5: "Mei", 6: "Juni", 7: "Juli", 8: "Agustus",
    9: "September", 10: "Oktober", 11: "November", 12: "Desember",
}
BULAN_SHORT_ID = {
    1: "Jan", 2: "Feb", 3: "Mar", 4: "Apr",
    5: "Mei", 6: "Jun", 7: "Jul", 8: "Agu",
    9: "Sep", 10: "Okt", 11: "Nov", 12: "Des",
}

# 26 OPD Simulasi (unit_key & rls_email dipertahankan agar RLS tetap kompatibel)
UNITS_SPEC = [
    ("UNIT_01", "Dinas Kesehatan (Simulasi)", "Pelayanan Dasar", "dr. Hendra Wijaya", "Sesuai Target", 0.91, 1.00),
    ("UNIT_02", "Dinas Pendidikan & Kebudayaan", "Pelayanan Dasar", "Ratna Puspita", "Sesuai Target", 0.93, 1.15),
    ("UNIT_03", "Dinas Pekerjaan Umum & Penataan Ruang", "Infrastruktur & Ekonomi", "Ir. Bambang Sutrisno", "Serapan Rendah", 0.68, 1.25),
    ("UNIT_04", "Dinas Pengairan & Tata Ruang", "Infrastruktur & Ekonomi", "Dedi Kurniawan", "Sesuai Target", 0.89, 0.55),
    ("UNIT_05", "BPKAD (Keuangan & Aset Daerah)", "Tata Kelola & Pemerintahan", "Fajar Setyadi (Sim)", "Sesuai Target", 0.94, 0.70),
    ("UNIT_06", "Badan Pendapatan Daerah (Bapenda)", "Tata Kelola & Pemerintahan", "Siti Rahmawati", "Sesuai Target", 0.92, 0.45),
    ("UNIT_07", "Dinas Pertanian & Ketahanan Pangan", "Infrastruktur & Ekonomi", "Agus Santoso", "Sesuai Target", 0.87, 0.50),
    ("UNIT_08", "Dinas Perdagangan, Koperasi & UMKM", "Infrastruktur & Ekonomi", "Rina Oktaviani", "Risiko Lampaui Pagu", 1.02, 0.42),
    ("UNIT_09", "Dinas Komunikasi & Informatika", "Tata Kelola & Pemerintahan", "Budi Prasetyo", "Sesuai Target", 0.95, 0.48),
    ("UNIT_10", "Dinas Perhubungan", "Infrastruktur & Ekonomi", "Taufik Hidayat", "Sesuai Target", 0.88, 0.44),
    ("UNIT_11", "Dinas Lingkungan Hidup", "Pelayanan Dasar", "Lestari Ningrum", "Serapan Rendah", 0.71, 0.46),
    ("UNIT_12", "Dinas Sosial", "Pelayanan Dasar", "Yudi Hartono", "Sesuai Target", 0.90, 0.52),
    ("UNIT_13", "Dinas Kependudukan & Catatan Sipil", "Tata Kelola & Pemerintahan", "Maya Anggraini", "Sesuai Target", 0.92, 0.30),
    ("UNIT_14", "Dinas Penanaman Modal & PTSP", "Infrastruktur & Ekonomi", "Eko Saputra", "Sesuai Target", 0.89, 0.28),
    ("UNIT_15", "BKPSDM (Kepegawaian & SDM)", "Tata Kelola & Pemerintahan", "Nia Kurniasih", "Sesuai Target", 0.91, 0.34),
    ("UNIT_16", "Inspektorat Daerah", "Tata Kelola & Pemerintahan", "Arif Rahman", "Sesuai Target", 0.90, 0.32),
    ("UNIT_17", "Bappeda (Perencanaan & Litbang)", "Tata Kelola & Pemerintahan", "Dewi Kartika", "Serapan Rendah", 0.73, 0.36),
    ("UNIT_18", "Dinas Pemberdayaan Masyarakat Desa", "Pelayanan Dasar", "Hadi Kusuma", "Sesuai Target", 0.89, 0.38),
    ("UNIT_19", "Dinas Pemuda, Olahraga & Pariwisata", "Pelayanan Dasar", "Andi Pratama", "Risiko Lampaui Pagu", 1.03, 0.35),
    ("UNIT_20", "Dinas Tenaga Kerja & Transmigrasi", "Infrastruktur & Ekonomi", "Sari Wulandari", "Sesuai Target", 0.87, 0.33),
    ("UNIT_21", "Dinas Pemberdayaan Perempuan & Anak", "Pelayanan Dasar", "Fitri Handayani", "Sesuai Target", 0.90, 0.25),
    ("UNIT_22", "Dinas Perumahan & Permukiman", "Infrastruktur & Ekonomi", "Rizky Ramadhan", "Serapan Rendah", 0.69, 0.49),
    ("UNIT_23", "Sekretariat Daerah (Setda)", "Tata Kelola & Pemerintahan", "Wahyu Nugroho", "Risiko Lampaui Pagu", 1.01, 0.58),
    ("UNIT_24", "Sekretariat DPRD", "Tata Kelola & Pemerintahan", "Teguh Wibowo", "Sesuai Target", 0.92, 0.45),
    ("UNIT_25", "Satpol PP & Pemadam Kebakaran", "Pelayanan Dasar", "Joko Susilo", "Risiko Lampaui Pagu", 1.02, 0.40),
    ("UNIT_26", "BPBD (Penanggulangan Bencana)", "Pelayanan Dasar", "Bayu Setiawan", "Sesuai Target", 0.88, 0.30),
]

# 18 Kode Rekening Belanja Standar (5.1 Belanja Operasi vs 5.2 Belanja Modal)
ACCOUNTS_SPEC = [
    ("ACC_5101", "5.1.01.01", "Belanja Gaji & Tunjangan ASN", "5.1 - Belanja Operasi", "Belanja Pegawai", 0, 0, "PPh21", 0.34),
    ("ACC_5102", "5.1.01.02", "Tambahan Penghasilan Pegawai (TPP)", "5.1 - Belanja Operasi", "Belanja Pegawai", 0, 0, "PPh21", 0.08),
    ("ACC_5103", "5.1.02.01", "Belanja ATK & Bahan Habis Pakai", "5.1 - Belanja Operasi", "Barang Habis Pakai", 0, 10_000_000, "PPN+PPh22", 0.05),
    ("ACC_5104", "5.1.02.02", "Belanja Listrik, Air & Internet", "5.1 - Belanja Operasi", "Jasa & Utilitas", 0, 0, "Bebas Pajak", 0.04),
    ("ACC_5105", "5.1.02.03", "Pemeliharaan Rutin Gedung & Kendaraan", "5.1 - Belanja Operasi", "Pemeliharaan & Operasional", 0, 10_000_000, "PPN+PPh23", 0.05),
    ("ACC_5106", "5.1.02.04", "Belanja Perjalanan Dinas", "5.1 - Belanja Operasi", "Jasa & Utilitas", 0, 0, "Bebas Pajak", 0.04),
    ("ACC_5107", "5.1.02.05", "Belanja Makan & Minum Rapat/Kegiatan", "5.1 - Belanja Operasi", "Jasa & Utilitas", 0, 0, "PBJT_10", 0.03),
    ("ACC_5108", "5.1.02.06", "Belanja Lisensi Software & Jasa Konsultan", "5.1 - Belanja Operasi", "Pemeliharaan & Operasional", 0, 0, "PPN+PPh23", 0.04),
    ("ACC_5109", "5.1.02.07", "Honorarium Narasumber & Tenaga Ahli", "5.1 - Belanja Operasi", "Jasa & Utilitas", 0, 0, "PPh21", 0.03),
    ("ACC_5110", "5.1.02.08", "Belanja Cetak, Penggandaan & Publikasi", "5.1 - Belanja Operasi", "Barang Habis Pakai", 0, 10_000_000, "PPN+PPh22", 0.02),
    ("ACC_5111", "5.1.05.01", "Belanja Hibah & Bantuan ke Masyarakat", "5.1 - Belanja Operasi", "Hibah & Bantuan", 0, 0, "Bebas Pajak", 0.06),
    ("ACC_5201", "5.2.02.01", "Modal Peralatan Komputer & Server IT", "5.2 - Belanja Modal", "Peralatan IT & Kantor", 1, 10_000_000, "PPN+PPh22", 0.04),
    ("ACC_5202", "5.2.02.02", "Modal Alat Kesehatan & Teknis Lapangan", "5.2 - Belanja Modal", "Mesin & Peralatan", 1, 10_000_000, "PPN+PPh22", 0.05),
    ("ACC_5203", "5.2.02.03", "Modal Kendaraan Dinas Operasional", "5.2 - Belanja Modal", "Kendaraan Dinas", 1, 25_000_000, "PPN+PPh22", 0.03),
    ("ACC_5204", "5.2.03.01", "Modal Pembangunan & Rehabilitasi Gedung", "5.2 - Belanja Modal", "Gedung & Bangunan", 1, 25_000_000, "PPh4_2", 0.04),
    ("ACC_5205", "5.2.04.01", "Modal Jalan, Irigasi & Drainase", "5.2 - Belanja Modal", "Jalan, Irigasi & Jaringan", 1, 50_000_000, "PPh4_2", 0.04),
    ("ACC_5206", "5.2.02.04", "Modal Mebel & Perlengkapan Kantor", "5.2 - Belanja Modal", "Peralatan IT & Kantor", 1, 10_000_000, "PPN+PPh22", 0.01),
    ("ACC_5207", "5.2.05.01", "Modal Aplikasi & Sistem Informasi Daerah", "5.2 - Belanja Modal", "Aset Tak Berwujud", 1, 25_000_000, "PPN+PPh23", 0.01),
]

MONTH_WEIGHTS_BUDGET = {
    1: 0.065, 2: 0.070, 3: 0.080,
    4: 0.080, 5: 0.082, 6: 0.090,
    7: 0.085, 8: 0.085, 9: 0.088,
    10: 0.090, 11: 0.095, 12: 0.090,
}

# Pola serapan khas Pemda: pelan di Q1 -> lonjakan pencairan di Q4 (Okt-Des)
MONTH_SPEND_MULTIPLIER = {
    1: 0.62, 2: 0.72, 3: 0.85,
    4: 0.88, 5: 0.92, 6: 1.02,
    7: 0.95, 8: 0.98, 9: 1.04,
    10: 1.10, 11: 1.24, 12: 1.32,
}

SAMPLE_ITEMS_OPEX = {
    "ACC_5101": ["Pembayaran Gaji Pokok & Tunjangan ASN Bulanan", "Realisasi Gaji Pegawai Tetap & PPPK"],
    "ACC_5102": ["Pembayaran TPP & Insentif Kinerja Bulanan", "Realisasi Tambahan Penghasilan Staf Operasional"],
    "ACC_5103": ["Pengadaan Kertas HVS, Toner & ATK Kantor", "Belanja Bahan Pakai Habis Administrasi OPD"],
    "ACC_5104": ["Pembayaran Tagihan Listrik, PDAM & Fiber Internet", "Langganan Layanan Telekomunikasi & Daya Kantor"],
    "ACC_5105": ["Servis Berkala AC, Genset & Kendaraan Dinas", "Pemeliharaan Rutin Fasilitas Gedung Kantor"],
    "ACC_5106": ["Perjalanan Dinas Pengawasan & Audit Lapangan", "Biaya Koordinasi Teknis Lintas Wilayah"],
    "ACC_5107": ["Konsumsi Rapat Koordinasi & Asistensi OPD", "Makan Minum Rapat Evaluasi Serapan Anggaran"],
    "ACC_5108": ["Perpanjangan Lisensi Sistem & Jasa Pendampingan IT", "Audit Keamanan Informasi & Pemeliharaan Aplikasi"],
    "ACC_5109": ["Honorarium Tim Teknis & Narasumber Bimbingan Teknis", "Honorarium Penilai Independen Kegiatan Daerah"],
    "ACC_5110": ["Cetak Formulir SPJ, Blangko & Dokumen Resmi", "Penggandaan Materi Sosialisasi Peraturan Daerah"],
    "ACC_5111": ["Penyaluran Bantuan Sarana Usaha UMKM (Hibah)", "Pengadaan Paket Bantuan Kesehatan Masyarakat"],
}

SAMPLE_ITEMS_CAPEX = {
    "ACC_5201": ["Pengadaan Server Rak Pusat Data & UPS", "Belanja Komputer Kerja & Switch Jaringan Kantor"],
    "ACC_5202": ["Pengadaan Alat Pemeriksaan Laboratorium Kesehatan", "Belanja Peralatan Survei & Ukur Teknis Lapangan"],
    "ACC_5203": ["Pengadaan Kendaraan Operasional Lapangan Unit", "Belanja Mobil Layanan Cepat Tanggap Daerah"],
    "ACC_5204": ["Rehabilitasi Gedung Pelayanan Terpadu OPD", "Renovasi Atap & Instalasi Listrik Gedung Arsip"],
    "ACC_5205": ["Peningkatan & Pengaspalan Jalan Ruas Kabupaten", "Rehabilitasi Saluran Drainase & Gorong-Gorong"],
    "ACC_5206": ["Pengadaan Meja Kerja Modular & Lemari Arsip Besi", "Belanja Kursi Ruang Rapat & Perlengkapan Sidang"],
    "ACC_5207": ["Pengembangan Modul Integrasi Dashboard Keuangan", "Lisensi Permanen Sistem Arsip Digital Daerah"],
}


def compute_tax(gross: int, tax_type: str) -> int:
    """Hitung simulasi pajak pemotongan/pemungutan standar."""
    if tax_type == "Bebas Pajak":
        return 0
    if tax_type == "PPh21":
        return int(round(gross * 0.05))
    if tax_type == "PBJT_10":
        dpp = gross / 1.10
        return int(round(dpp * 0.10))
    if tax_type == "PPN+PPh22":
        dpp = gross / 1.11
        return int(round(dpp * (0.11 + 0.015)))
    if tax_type == "PPN+PPh23":
        dpp = gross / 1.11
        return int(round(dpp * (0.11 + 0.02)))
    if tax_type == "PPh4_2":
        dpp = gross / 1.11
        return int(round(dpp * (0.11 + 0.0265)))
    return 0


def build_dim_date() -> list[dict]:
    rows = []
    start = dt.date(2025, 1, 1)
    end = dt.date(2026, 12, 31)
    cur = start
    while cur <= end:
        next_day = cur + dt.timedelta(days=1)
        is_me = 1 if next_day.month != cur.month else 0
        q = (cur.month - 1) // 3 + 1
        rows.append({
            "date_key": cur.isoformat(),
            "date_id": int(cur.strftime("%Y%m%d")),
            "year": cur.year,
            "quarter_num": q,
            "quarter_label": f"TA{cur.year} TW{q}",
            "month_num": cur.month,
            "month_name": BULAN_FULL_ID[cur.month],
            "month_short": BULAN_SHORT_ID[cur.month],
            "year_month": cur.strftime("%Y-%m"),
            "year_month_sort": cur.year * 100 + cur.month,
            "day_of_month": cur.day,
            "is_month_end": is_me,
            "is_ytd_closed": 1 if cur <= AS_OF_DATE else 0,
        })
        cur = next_day
    return rows


def build_dim_unit() -> list[dict]:
    rows = []
    for u_key, u_name, sector, head, profile, target_abs, weight in UNITS_SPEC:
        slug = u_key.lower()
        rows.append({
            "unit_key": u_key,
            "unit_code": u_key.replace("_", "-"),
            "unit_name": u_name,
            "sector_group": sector,
            "unit_head_name": head,
            "rls_role": f"Role_{u_key}",
            "rls_email": f"{slug}.controller@finance-sim.local",
            "budget_tier": "Pagu Besar (>=120M)" if weight >= 0.7 else ("Pagu Menengah (60M-119M)" if weight >= 0.42 else "Pagu Kecil (<60M)"),
            "profile_benchmark": profile,
            "target_absorption_pct": round(target_abs * 100, 1),
        })
    return rows


def build_dim_account() -> list[dict]:
    rows = []
    for a_key, code, name, e_class, group, is_cap, thresh, tax_t, weight in ACCOUNTS_SPEC:
        rows.append({
            "account_key": a_key,
            "account_code": code,
            "account_name": name,
            "expense_class": e_class,
            "account_group": group,
            "is_capex": is_cap,
            "cap_threshold_idr": thresh,
            "default_tax_type": tax_t,
            "alloc_weight": weight,
        })
    return rows


def build_facts(rng: random.Random) -> tuple[list[dict], list[dict]]:
    total_weight = sum(u[6] for u in UNITS_SPEC)
    annual_targets = {2025: 2_650_000_000_000, 2026: 2_840_000_000_000}

    budget_rows: list[dict] = []
    ledger_rows: list[dict] = []
    tx_counter = 1

    for year, target_total in annual_targets.items():
        for u_key, u_name, sector, head, profile, target_abs, u_weight in UNITS_SPEC:
            unit_annual = target_total * (u_weight / total_weight)

            unit_accounts = []
            for acc in ACCOUNTS_SPEC:
                a_key = acc[0]
                if a_key == "ACC_5205" and u_key not in ("UNIT_03", "UNIT_04", "UNIT_10", "UNIT_22"):
                    continue
                if a_key == "ACC_5111" and u_key not in ("UNIT_01", "UNIT_07", "UNIT_08", "UNIT_12", "UNIT_18"):
                    continue
                unit_accounts.append(acc)

            acc_w_sum = sum(a[8] for a in unit_accounts)

            for month in range(1, 13):
                m_date = dt.date(year, month, 1).isoformat()
                m_end_day = (dt.date(year + (month // 12), (month % 12) + 1, 1) - dt.timedelta(days=1)).day
                m_weight = MONTH_WEIGHTS_BUDGET[month]
                spend_mult = MONTH_SPEND_MULTIPLIER[month]

                for a_key, a_code, a_name, e_class, a_group, is_cap, thresh, tax_t, a_weight in unit_accounts:
                    b_amt = int(round((unit_annual * (a_weight / acc_w_sum) * m_weight) / 1_000_000)) * 1_000_000
                    if b_amt <= 0:
                        continue

                    budget_rows.append({
                        "budget_id": f"BDG-{year}{month:02d}-{u_key[-2:]}-{a_key[-4:]}",
                        "date_key": m_date,
                        "unit_key": u_key,
                        "account_key": a_key,
                        "approved_budget_idr": b_amt,
                    })

                    if year == 2026 and month == 12:
                        continue

                    noise = rng.uniform(0.93, 1.07)
                    profile_mult = target_abs
                    if profile == "Risiko Lampaui Pagu" and month >= 9 and a_key in ("ACC_5103", "ACC_5105", "ACC_5107"):
                        profile_mult = 1.14
                    elif profile == "Sesuai Target" and year == 2026:
                        profile_mult = min(0.98, target_abs + 0.04)

                    raw_month_actual = int(round(b_amt * profile_mult * spend_mult * noise / 10_000)) * 10_000
                    raw_month_actual = max(raw_month_actual, 1_000_000)

                    n_tx = 3 if b_amt >= 250_000_000 else 2
                    remaining = raw_month_actual

                    for i in range(n_tx):
                        if i == n_tx - 1:
                            gross = remaining
                        else:
                            share = rng.uniform(0.25, 0.50)
                            gross = int(round((remaining * share) / 10_000)) * 10_000
                            if i == 0 and a_key in ("ACC_5201", "ACC_5206") and remaining > 25_000_000 and rng.random() < 0.14:
                                gross = rng.choice([4_800_000, 6_250_000, 7_900_000, 8_750_000, 9_400_000])
                            gross = max(gross, 500_000)
                            remaining -= gross
                        if gross <= 0:
                            continue

                        if i == n_tx - 1 and rng.random() < 0.24:
                            day = rng.randint(max(28, m_end_day - 2), m_end_day)
                        else:
                            day = rng.randint(3, min(26, m_end_day))
                        post_date = dt.date(year, month, day)

                        tax_exp = compute_tax(gross, tax_t)
                        tax_rec = tax_exp
                        settled = gross
                        settle_date_str = post_date.isoformat()
                        recon_status = "Cocok (Matched)"
                        gov_flag = "Bersih"
                        open_ex = "Tidak"
                        aging_days = 0
                        aging_bucket = "Selesai / Cair"
                        root_cause = "Cocok antara BKU OPD dan Pencairan SP2D Bank"

                        roll = rng.random()
                        is_active_recon_window = (year == 2026 and month >= 9)

                        # Skenario 1: Beda Waktu (Cutoff akhir bulan)
                        if is_active_recon_window and day >= 28 and roll < 0.22:
                            recon_status = "Beda Waktu (Cutoff)"
                            settled = 0
                            settle_date_str = ""
                            open_ex = "Ya"
                            aging_days = max(1, (AS_OF_DATE - post_date).days)
                            root_cause = "SPM/SP2D terbit di akhir bulan; proses kliring kas bank berjalan"

                        # Skenario 2: Selisih Pembulatan Pajak (Rp 1 - Rp 100)
                        elif is_active_recon_window and 0.22 <= roll < 0.29 and tax_t != "Bebas Pajak":
                            delta = rng.choice([-75, -45, -18, -5, -1, 1, 4, 15, 38, 85])
                            tax_rec = max(0, tax_exp + delta)
                            settled = gross - delta
                            recon_status = "Selisih Pembulatan Pajak"
                            gov_flag = "Selisih Pembulatan Pajak"
                            open_ex = "Ya"
                            aging_days = max(1, (AS_OF_DATE - post_date).days)
                            root_cause = "Beda pembulatan desimal antara Excel OPD, Billing NTPN & SIPD"

                        # Skenario 3: Salah Catat / Dobel Input pada BKU Manual OPD
                        elif is_active_recon_window and 0.29 <= roll < 0.305 and gross >= 10_000_000:
                            err_amt = int(round(gross * rng.uniform(0.15, 0.50) / 100_000)) * 100_000
                            settled = max(0, gross - err_amt)
                            recon_status = "Salah Catat BKU OPD"
                            open_ex = "Ya"
                            aging_days = max(1, (AS_OF_DATE - post_date).days)
                            root_cause = "Kelebihan catat atau input ganda pada BKU manual OPD vs SP2D Bank"

                        # Audit Klasifikasi 5.1 Operasi vs 5.2 Modal khusus baris yang sudah cocok bank
                        tx_desc = rng.choice(SAMPLE_ITEMS_OPEX.get(a_key, SAMPLE_ITEMS_CAPEX.get(a_key, ["Belanja Operasional OPD"])))
                        if recon_status == "Cocok (Matched)":
                            gov_roll = rng.random()
                            if a_key in ("ACC_5103", "ACC_5105") and gross >= 15_000_000 and gov_roll < 0.035:
                                gov_flag = "Indikasi Aset Modal di 5.1 Operasi"
                                tx_desc = "Pengadaan Server & Perangkat Keras (Salah Masuk 5.1 Operasi)"
                            elif a_key in ("ACC_5201", "ACC_5206") and gross <= 9_500_000:
                                gov_flag = "Di Bawah Kapitalisasi di 5.2 Modal"
                                tx_desc = "Pengadaan Perlengkapan Kecil < Kapitalisasi (Masuk 5.2 Modal)"
                            elif a_key == "ACC_5202" and u_key in ("UNIT_01", "UNIT_12") and gov_roll < 0.03:
                                gov_flag = "Barang Serah Masyarakat di 5.2 Modal"
                                tx_desc = "Paket Alat Kesehatan Serah Masyarakat (Seharusnya 5.1 Hibah)"

                        if open_ex == "Ya":
                            if aging_days <= 7:
                                aging_bucket = "0-7 Hari"
                            elif aging_days <= 30:
                                aging_bucket = "8-30 Hari"
                            else:
                                aging_bucket = ">30 Hari (Kritis)"

                        net_ledger = gross - tax_rec
                        variance = gross - settled

                        ledger_rows.append({
                            "tx_id": f"TX-{tx_counter:06d}",
                            "voucher_no": f"SPM-{year}{month:02d}-{tx_counter:05d}",
                            "date_key": post_date.isoformat(),
                            "bank_settlement_date": settle_date_str,
                            "unit_key": u_key,
                            "account_key": a_key,
                            "tx_description": tx_desc,
                            "gross_ledger_idr": gross,
                            "tax_recorded_idr": tax_rec,
                            "tax_expected_idr": tax_exp,
                            "net_ledger_idr": net_ledger,
                            "bank_settled_idr": settled,
                            "recon_variance_idr": variance,
                            "recon_status": recon_status,
                            "governance_flag": gov_flag,
                            "is_open_exception": open_ex,
                            "aging_days": aging_days,
                            "aging_bucket": aging_bucket,
                            "exception_root_cause": root_cause,
                            "pic_owner": head,
                        })
                        tx_counter += 1

    return budget_rows, ledger_rows


def write_csv(path: Path, rows: list[dict]) -> None:
    if not rows:
        raise ValueError(f"No rows to write for {path}")
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)


def write_uat_summary(
    dim_date: list[dict],
    dim_unit: list[dict],
    dim_account: list[dict],
    budget_rows: list[dict],
    ledger_rows: list[dict],
) -> None:
    by_year_budget = defaultdict(int)
    for r in budget_rows:
        y = int(r["date_key"][:4])
        by_year_budget[y] += r["approved_budget_idr"]

    by_year_ledger = defaultdict(int)
    by_year_settled = defaultdict(int)
    by_year_var = defaultdict(int)
    by_status_2026 = defaultdict(lambda: [0, 0])
    by_aging_open = defaultdict(lambda: [0, 0])
    by_gov_2026 = defaultdict(int)

    unit_totals_2026 = defaultdict(lambda: [0, 0, 0])
    for r in budget_rows:
        if r["date_key"].startswith("2026"):
            unit_totals_2026[r["unit_key"]][0] += r["approved_budget_idr"]

    for r in ledger_rows:
        y = int(r["date_key"][:4])
        by_year_ledger[y] += r["gross_ledger_idr"]
        by_year_settled[y] += r["bank_settled_idr"]
        by_year_var[y] += r["recon_variance_idr"]

        if y == 2026:
            st = r["recon_status"]
            by_status_2026[st][0] += 1
            by_status_2026[st][1] += r["recon_variance_idr"]
            by_gov_2026[r["governance_flag"]] += 1
            unit_totals_2026[r["unit_key"]][1] += r["gross_ledger_idr"]
            unit_totals_2026[r["unit_key"]][2] += r["recon_variance_idr"]

        if r["is_open_exception"] == "Ya":
            ab = r["aging_bucket"]
            by_aging_open[ab][0] += 1
            by_aging_open[ab][1] += r["recon_variance_idr"]

    lines = [
        "# Ringkasan Kontrol Angka UAT — Dashboard BPKAD & 26 OPD",
        "",
        f"Dibangkitkan secara deterministik (Seed={SEED}, Cut-off YTD={AS_OF_DATE.isoformat()}).",
        "Cocokkan seluruh angka Card & Tabel Power BI dengan angka kontrol di bawah ini (Target Selisih = **Rp 0**).",
        "",
        "## 1. Jumlah Baris Star Schema",
        f"- `dim_date.csv`: **{len(dim_date):,}** baris",
        f"- `dim_unit.csv`: **{len(dim_unit):,}** baris (26 OPD)",
        f"- `dim_account.csv`: **{len(dim_account):,}** baris (11 Belanja Operasi + 7 Belanja Modal)",
        f"- `fact_budget_plan.csv`: **{len(budget_rows):,}** baris",
        f"- `fact_financial_ledger.csv`: **{len(ledger_rows):,}** baris",
        "",
        "## 2. Total Kontrol Eksekutif Tahunan (Rp)",
        "| Tahun Anggaran | Total Pagu Anggaran (Rp) | Realisasi Tercatat BKU (Rp) | Serapan % | Dana Cair SP2D Bank (Rp) | Selisih Rekon Netto (Rp) |",
        "| :---: | ---: | ---: | ---: | ---: | ---: |",
    ]

    for y in (2025, 2026):
        b = by_year_budget[y]
        a = by_year_ledger[y]
        s = by_year_settled[y]
        v = by_year_var[y]
        abs_pct = (a / b * 100) if b else 0
        lines.append(f"| **{y}** | {b:,} | {a:,} | {abs_pct:.2f}% | {s:,} | {v:,} |")

    tot_b = sum(by_year_budget.values())
    tot_a = sum(by_year_ledger.values())
    tot_s = sum(by_year_settled.values())
    tot_v = sum(by_year_var.values())
    lines.append(f"| **2025+2026** | {tot_b:,} | {tot_a:,} | {(tot_a / tot_b * 100):.2f}% | {tot_s:,} | {tot_v:,} |")

    lines += [
        "",
        "## 3. Rincian Status Rekonsiliasi TA 2026",
        "| Status Rekon | Jumlah Transaksi | Selisih Netto (Rp) |",
        "| :--- | ---: | ---: |",
    ]
    for st, (cnt, var) in sorted(by_status_2026.items()):
        lines.append(f"| {st} | {cnt:,} | {var:,} |")

    lines += [
        "",
        "## 4. Rincian Umur Selisih Terbuka (`is_open_exception = Ya`)",
        "| Kelompok Umur | Jumlah Kasus | Nilai Selisih Terbuka (Rp) |",
        "| :--- | ---: | ---: |",
    ]
    for bucket in ("0-7 Hari", "8-30 Hari", ">30 Hari (Kritis)"):
        cnt, var = by_aging_open[bucket]
        lines.append(f"| {bucket} | {cnt:,} | {var:,} |")

    lines += [
        "",
        "## 5. Temuan Audit Belanja (5.1 Operasi vs 5.2 Modal) & Pajak TA 2026",
        "| Flag Audit | Jumlah Transaksi |",
        "| :--- | ---: |",
    ]
    for flg, cnt in sorted(by_gov_2026.items()):
        lines.append(f"| {flg} | {cnt:,} |")

    lines += [
        "",
        "## 6. Sampel Uji RLS per OPD (`View As Role` — TA 2026)",
        "| Kode OPD | Pagu Anggaran 2026 (Rp) | Realisasi BKU 2026 (Rp) | Serapan % | Selisih Rekon (Rp) |",
        "| :--- | ---: | ---: | ---: | ---: |",
    ]
    for uk in ("UNIT_01", "UNIT_03", "UNIT_05", "UNIT_08", "UNIT_25"):
        b, a, v = unit_totals_2026[uk]
        lines.append(f"| **{uk}** | {b:,} | {a:,} | {(a / b * 100):.2f}% | {v:,} |")

    (DOCS_DIR / "UAT_CONTROL_SUMMARY.md").write_text("\n".join(lines), encoding="utf-8")


def main() -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    DOCS_DIR.mkdir(parents=True, exist_ok=True)

    rng = random.Random(SEED)
    dim_date = build_dim_date()
    dim_unit = build_dim_unit()
    dim_account = build_dim_account()
    budget_rows, ledger_rows = build_facts(rng)

    write_csv(DATA_DIR / "dim_date.csv", dim_date)
    write_csv(DATA_DIR / "dim_unit.csv", dim_unit)
    write_csv(DATA_DIR / "dim_account.csv", dim_account)
    write_csv(DATA_DIR / "fact_budget_plan.csv", budget_rows)
    write_csv(DATA_DIR / "fact_financial_ledger.csv", ledger_rows)
    write_uat_summary(dim_date, dim_unit, dim_account, budget_rows, ledger_rows)

    print("DATASET_ID_GENERATED_OK", len(budget_rows), len(ledger_rows))


if __name__ == "__main__":
    main()
