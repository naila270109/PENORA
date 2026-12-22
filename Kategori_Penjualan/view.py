"""Modul kategori_penjualan - view.py: tampilan menu CLI untuk Kategori Penjualan."""
import utils
from . import core

KOLOM_TABEL = [('ID', 'id'), ('Keterangan', 'keterangan')]


def tampilkan_semua():
    utils.cetak_tabel("Data Kategori Penjualan", KOLOM_TABEL, core.tampil_semua())


def isi_form(lama=None):
    """Meminta pengguna mengisi tiap kolom. `lama` berisi nilai awal saat mengubah."""
    isian = {}
    for nama, jenis, rujukan in core.KOLOM:
        if rujukan is not None:
            utils.tampilkan_rujukan(rujukan)
        label = nama.replace("_", " ").capitalize()
        bawaan = lama[nama] if lama else None
        isian[nama] = utils.baca_nilai(label, jenis, bawaan)
    return isian


def form_tambah():
    print("\n--- Tambah Kategori Penjualan ---")
    berhasil, pesan = core.tambah(isi_form())
    print(("[OK] " if berhasil else "[!] ") + pesan)


def form_ubah():
    tampilkan_semua()
    id_data = utils.baca_angka("ID yang diubah (0 = batal)", minimal=0)
    if id_data == 0:
        return
    lama = core.cari_by_id(id_data)
    if lama is None:
        print("[!] ID tidak ditemukan.")
        return
    print("Kosongkan isian (Enter) untuk mempertahankan nilai lama.")
    berhasil, pesan = core.ubah(id_data, isi_form(lama))
    print(("[OK] " if berhasil else "[!] ") + pesan)


def form_hapus():
    tampilkan_semua()
    id_data = utils.baca_angka("ID yang dihapus (0 = batal)", minimal=0)
    if id_data == 0:
        return
    if not utils.baca_bool(f"Yakin hapus ID {id_data}?"):
        print("Penghapusan dibatalkan.")
        return
    berhasil, pesan = core.hapus(id_data)
    print(("[OK] " if berhasil else "[!] ") + pesan)


def menu_utama(pengguna=None):
    pilihan = [
        ("Tampilkan data", tampilkan_semua),
        ("Tambah data", form_tambah),
        ("Ubah data", form_ubah),
        ("Hapus data", form_hapus),
    ]
    while True:
        nomor = utils.tampil_menu("Kelola Kategori Penjualan", [teks for teks, _ in pilihan])
        if nomor == 0:
            return
        if 1 <= nomor <= len(pilihan):
            try:
                pilihan[nomor - 1][1]()
            except (KeyboardInterrupt, EOFError):
                print("\n[!] Input dibatalkan, kembali ke menu.")
            except (KeyError, TypeError, AttributeError):
                print("[!] Struktur data tidak valid, periksa isi file JSON di folder data.")
        else:
            print("[!] Pilihan tidak tersedia.")