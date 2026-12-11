"""Kasir Toko ATK PENORA - menu utama (daftar menu kasir dan admin)."""
import utils
from Barang import view as barang_view
from Diskon import view as diskon_view
from Kategori_Barang import view as kategori_barang_view
from Kategori_Penjualan import view as kategori_penjualan_view
from Kategori_Perhitungan import view as kategori_perhitungan_view
from Kategori_Presentase import view as kategori_persentase_view
from Laporan_Harian import view as laporan_harian_view
from Metode_Pembayaran import view as metode_pembayaran_view
from Presentase_Penjualan import view as persentase_penjualan_view
from Role import view as role_view
from Transaksi import view as transaksi_view
from Transaksi_Detail import view as transaksi_detail_view
from User import view as user_view

# Menu untuk kasir dan admin: (judul menu, fungsi menu_utama modul)
MENU_KASIR = [
    ("Transaksi penjualan", transaksi_view.menu_utama),
    ("Detail transaksi", transaksi_detail_view.menu_utama),
    ("Lihat barang", barang_view.menu_utama),
    ("Laporan harian", laporan_harian_view.menu_utama),
]

MENU_ADMIN = MENU_KASIR + [
    ("Kelola kategori barang", kategori_barang_view.menu_utama),
    ("Kelola kategori penjualan", kategori_penjualan_view.menu_utama),
    ("Kelola kategori perhitungan", kategori_perhitungan_view.menu_utama),
    ("Kelola kategori persentase", kategori_persentase_view.menu_utama),
    ("Kelola persentase penjualan", persentase_penjualan_view.menu_utama),
    ("Kelola diskon", diskon_view.menu_utama),
    ("Kelola metode pembayaran", metode_pembayaran_view.menu_utama),
    ("Kelola role", role_view.menu_utama),
    ("Kelola user", user_view.menu_utama),
]


def jalankan(pengguna):
    """Menampilkan menu sesuai role pengguna sampai pengguna memilih keluar."""
    menu = MENU_ADMIN if utils.adalah_admin(pengguna) else MENU_KASIR
    while True:
        nomor = utils.tampil_menu("Kasir Toko ATK PENORA", [judul for judul, _ in menu],
                                  teks_nol="Keluar")
        if nomor == 0:
            print("Terima kasih, sampai jumpa!")
            return
        if 1 <= nomor <= len(menu):
            menu[nomor - 1][1](pengguna)
        else:
            print("[!] Pilihan tidak tersedia.")