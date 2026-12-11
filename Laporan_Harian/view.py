"""Modul laporan_harian - view.py: tampilan laporan pendapatan harian."""
import utils
from . import core

KOLOM_TABEL = [
    ("Tanggal", "tanggal"),
    ("Jml Transaksi", "jumlah_transaksi"),
    ("Total Penjualan", lambda r: utils.format_rupiah(r["total_penjualan"])),
    ("Total Diskon", lambda r: utils.format_rupiah(r["total_diskon"])),
    ("Laba Kotor", lambda r: utils.format_rupiah(r["laba_kotor"])),
]


def tampilkan_semua():
    laporan = core.tampil_semua()
    utils.cetak_tabel("Laporan Harian", KOLOM_TABEL, laporan)
    if laporan:
        total = core.total_keseluruhan(laporan)
        print(f"Total {total['jumlah_transaksi']} transaksi | "
              f"penjualan {utils.format_rupiah(total['total_penjualan'])} | "
              f"laba kotor {utils.format_rupiah(total['laba_kotor'])}")


def tampilkan_per_tanggal():
    tanggal = utils.baca_tanggal("Tanggal laporan")
    rekap = core.cari_tanggal(tanggal)
    if rekap is None:
        print(f"[!] Tidak ada transaksi pada {tanggal}.")
        return
    utils.cetak_tabel(f"Laporan {tanggal}", KOLOM_TABEL, [rekap])
    kolom = [
        ("No. Transaksi", "no_transaksi"),
        ("Waktu", "waktu"),
        ("Total Bayar", lambda t: utils.format_rupiah(t["total_bayar"])),
        ("Laba Kotor", lambda t: utils.format_rupiah(t["laba_kotor"])),
    ]
    utils.cetak_tabel("Rincian Transaksi", kolom, core.rincian_transaksi(tanggal))


def menu_utama(pengguna=None):
    pilihan = [
        ("Tampilkan semua laporan harian", tampilkan_semua),
        ("Tampilkan laporan per tanggal", tampilkan_per_tanggal),
    ]
    while True:
        nomor = utils.tampil_menu("Laporan Harian", [teks for teks, _ in pilihan])
        if nomor == 0:
            return
        if 1 <= nomor <= len(pilihan):
            pilihan[nomor - 1][1]()
        else:
            print("[!] Pilihan tidak tersedia.")