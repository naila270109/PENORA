"""Modul transaksi_detail - view.py: tampilan detail barang per transaksi."""
import utils
from Barang import core as Barang_core
from . import core


def _nama_barang(id_barang):
    barang = Barang_core.cari_by_id(id_barang)
    return barang["nama_barang"] if barang else f"Barang #{id_barang}"


KOLOM_TABEL = [
    ("ID", "id"),
    ("ID Transaksi", "id_transaksi"),
    ("Barang", lambda d: _nama_barang(d["id_barang"])),
    ("Harga Jual", lambda d: utils.format_rupiah(d["harga_jual"])),
    ("Qty", "qty"),
    ("Sub Total", lambda d: utils.format_rupiah(d["sub_total"])),
]


def tampilkan_semua():
    utils.cetak_tabel("Semua Detail Transaksi", KOLOM_TABEL, core.tampil_semua())


def tampilkan_per_transaksi():
    id_transaksi = utils.baca_angka("ID transaksi", minimal=1)
    if not utils.id_ada("transaksi", id_transaksi):
        print("[!] Transaksi tidak ditemukan.")
        return
    utils.cetak_tabel(f"Detail Transaksi #{id_transaksi}", KOLOM_TABEL,
                      core.tampil_by_transaksi(id_transaksi))


def form_tambah():
    id_transaksi = utils.baca_angka("ID transaksi", minimal=1)
    utils.cetak_tabel("Barang Aktif", [("ID", "id"), ("Nama", "nama_barang"), ("Stok", "stok")],
                      Barang_core.tampil_aktif())
    id_barang = utils.baca_angka("ID barang", minimal=1)
    qty = utils.baca_angka("Jumlah", minimal=1)
    berhasil, pesan = core.tambah_item(id_transaksi, id_barang, qty)
    print(("[OK] " if berhasil else "[!] ") + pesan)


def form_ubah_qty():
    id_transaksi = utils.baca_angka("ID transaksi", minimal=1)
    tampil_transaksi = core.tampil_by_transaksi(id_transaksi)
    utils.cetak_tabel(f"Detail Transaksi #{id_transaksi}", KOLOM_TABEL, tampil_transaksi)
    if not tampil_transaksi:
        return
    id_detail = utils.baca_angka("ID detail yang diubah (0 = batal)", minimal=0)
    if id_detail == 0:
        return
    qty_baru = utils.baca_angka("Jumlah baru", minimal=1)
    berhasil, pesan = core.ubah_qty(id_detail, qty_baru)
    print(("[OK] " if berhasil else "[!] ") + pesan)


def form_hapus():
    id_transaksi = utils.baca_angka("ID transaksi", minimal=1)
    tampil_transaksi = core.tampil_by_transaksi(id_transaksi)
    utils.cetak_tabel(f"Detail Transaksi #{id_transaksi}", KOLOM_TABEL, tampil_transaksi)
    if not tampil_transaksi:
        return
    id_detail = utils.baca_angka("ID detail yang dihapus (0 = batal)", minimal=0)
    if id_detail == 0:
        return
    if not utils.baca_bool("Yakin hapus barang ini dari transaksi?"):
        print("Penghapusan dibatalkan.")
        return
    berhasil, pesan = core.hapus_item(id_detail)
    print(("[OK] " if berhasil else "[!] ") + pesan)


def menu_utama(pengguna=None):
    pilihan = [
        ("Tampilkan semua detail", tampilkan_semua),
        ("Tampilkan detail per transaksi", tampilkan_per_transaksi),
        ("Tambah barang ke transaksi", form_tambah),
        ("Ubah jumlah barang", form_ubah_qty),
        ("Hapus barang dari transaksi", form_hapus),
    ]
    while True:
        nomor = utils.tampil_menu("Detail Transaksi", [teks for teks, _ in pilihan])
        if nomor == 0:
            return
        if 1 <= nomor <= len(pilihan):
            pilihan[nomor - 1][1]()
        else:
            print("[!] Pilihan tidak tersedia.")