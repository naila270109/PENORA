"""Modul barang - view.py: tampilan menu CLI untuk barang."""
import utils
from . import core

KOLOM_TABEL = [
    ("ID", "id"),
    ("Kat.", "id_kategori"),
    ("Nama Barang", "nama_barang"),
    ("Satuan", "satuan"),
    ("Harga Dasar", lambda b: utils.format_rupiah(b["harga_dasar"])),
    ("Stok", "stok"),
    ("Best Seller", "best_seller"),
    ("Aktif", "active"),
]


def tampilkan_semua():
    utils.cetak_tabel("Daftar Barang", KOLOM_TABEL, core.tampil_semua())


def cari_barang():
    kata = utils.baca_teks("Kata kunci nama barang")
    utils.cetak_tabel(f"Hasil pencarian '{kata}'", KOLOM_TABEL, core.cari_nama(kata))


def tampilkan_stok_menipis():
    batas = utils.baca_angka("Tampilkan barang dengan stok sampai", bawaan=10, minimal=0)
    utils.cetak_tabel(f"Stok <= {batas}", KOLOM_TABEL, core.stok_menipis(batas))


def isi_form(lama=None):
    isian = {}
    for nama, jenis, rujukan in core.KOLOM:
        if rujukan is not None:
            utils.tampilkan_rujukan(rujukan)
        label = nama.replace("_", " ").capitalize()
        bawaan = lama[nama] if lama else None
        isian[nama] = utils.baca_nilai(label, jenis, bawaan)
    return isian


def form_tambah():
    print("\n--- Tambah Barang ---")
    berhasil, pesan = core.tambah(isi_form())
    print(("[OK] " if berhasil else "[!] ") + pesan)


def form_ubah():
    tampilkan_semua()
    id_barang = utils.baca_angka("ID barang yang diubah (0 = batal)", minimal=0)
    if id_barang == 0:
        return
    lama = core.cari_by_id(id_barang)
    if lama is None:
        print("[!] ID barang tidak ditemukan.")
        return
    print("Tekan Enter untuk mempertahankan nilai lama.")
    berhasil, pesan = core.ubah(id_barang, isi_form(lama))
    print(("[OK] " if berhasil else "[!] ") + pesan)


def form_hapus():
    tampilkan_semua()
    id_barang = utils.baca_angka("ID barang yang dihapus (0 = batal)", minimal=0)
    if id_barang == 0:
        return
    if not utils.baca_bool(f"Yakin hapus barang ID {id_barang}?"):
        print("Penghapusan dibatalkan.")
        return
    berhasil, pesan = core.hapus(id_barang)
    print(("[OK] " if berhasil else "[!] ") + pesan)


def form_restok():
    tampilkan_semua()
    id_barang = utils.baca_angka("ID barang yang direstok (0 = batal)", minimal=0)
    if id_barang == 0:
        return
    jumlah = utils.baca_angka("Jumlah tambahan stok", minimal=1)
    berhasil, pesan = core.tambah_stok(id_barang, jumlah)
    print(("[OK] " if berhasil else "[!] ") + pesan)


def menu_utama(pengguna=None):
    pilihan = [
        ("Tampilkan semua barang", tampilkan_semua),
        ("Cari barang", cari_barang),
        ("Lihat stok menipis", tampilkan_stok_menipis),
    ]
    if utils.adalah_admin(pengguna):
        pilihan += [
            ("Tambah barang", form_tambah),
            ("Ubah barang", form_ubah),
            ("Hapus barang", form_hapus),
            ("Tambah stok (restok)", form_restok),
        ]
    while True:
        nomor = utils.tampil_menu("Kelola Barang", [teks for teks, _ in pilihan])
        if nomor == 0:
            return
        if 1 <= nomor <= len(pilihan):
            pilihan[nomor - 1][1]()
        else:
            print("[!] Pilihan tidak tersedia.")