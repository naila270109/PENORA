"""Modul laporan_harian - core.py: rekap pendapatan per tanggal dari transaksi."""
import utils

TABEL = "laporan_harian"


def susun_laporan():
    """Mengelompokkan transaksi per tanggal. Hasil: list dict urut tanggal."""
    per_tanggal = {}
    for transaksi in utils.muat("transaksi"):
        try:
            tanggal = transaksi["tanggal"]
            bayar = transaksi["total_bayar"]
            diskon = transaksi["total_diskon"]
            laba = transaksi["laba_kotor"]
            sum((bayar, diskon, laba))  # memastikan ketiganya angka
        except (KeyError, TypeError):
            print(f"[!] Transaksi ID {transaksi.get('id', '?')} dilewati: data tidak lengkap.")
            continue
        rekap = per_tanggal.setdefault(tanggal, {
            "tanggal": tanggal,
            "jumlah_transaksi": 0,
            "total_penjualan": 0,
            "total_diskon": 0,
            "laba_kotor": 0,
        })
        rekap["jumlah_transaksi"] += 1
        rekap["total_penjualan"] += bayar
        rekap["total_diskon"] += diskon
        rekap["laba_kotor"] += laba
    laporan = []
    for tanggal in sorted(per_tanggal):
        rekap = per_tanggal[tanggal]
        rekap["total_penjualan"] = round(rekap["total_penjualan"], 2)
        rekap["total_diskon"] = round(rekap["total_diskon"], 2)
        rekap["laba_kotor"] = round(rekap["laba_kotor"], 2)
        laporan.append(rekap)
    return laporan


def perbarui_laporan():
    """Menghitung ulang laporan dari transaksi lalu menyimpannya ke file JSON."""
    laporan = susun_laporan()
    utils.simpan(TABEL, laporan)
    return laporan


def tampil_semua():
    return perbarui_laporan()


def cari_tanggal(tanggal):
    for rekap in perbarui_laporan():
        if rekap["tanggal"] == tanggal:
            return rekap
    return None


def rincian_transaksi(tanggal):
    return [t for t in utils.muat("transaksi") if t["tanggal"] == tanggal]


def total_keseluruhan(laporan):
    """Menjumlahkan seluruh baris laporan menjadi satu baris total."""
    return {
        "jumlah_transaksi": sum(r["jumlah_transaksi"] for r in laporan),
        "total_penjualan": round(sum(r["total_penjualan"] for r in laporan), 2),
        "total_diskon": round(sum(r["total_diskon"] for r in laporan), 2),
        "laba_kotor": round(sum(r["laba_kotor"] for r in laporan), 2),
    }