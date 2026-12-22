"""Modul kategori_penjualan - core.py: logika data tabel kategori_penjualan."""
import utils

TABEL = "kategori_penjualan"

# Daftar kolom: (nama kolom, jenis data, tabel rujukan atau None)
KOLOM = (
    ('keterangan', 'teks', None),
)

# Kombinasi kolom yang tidak boleh sama dengan data lain
KOLOM_UNIK = (('keterangan',),)

# Tabel lain yang memakai id tabel ini: (nama tabel, nama kolom)
DIPAKAI_OLEH = (('persentase_penjualan', 'id_kategori_penjualan'), ('transaksi', 'id_kategori_penjualan'))

# Kesalahan yang muncul jika isi file JSON tidak sesuai struktur (kolom hilang atau tipe data salah)
ERROR_DATA = (KeyError, TypeError, AttributeError)
PESAN_DATA_RUSAK = "Struktur data tidak valid, periksa isi file JSON di folder data."


def tampil_semua():
    return utils.muat(TABEL)


def cari_by_id(id_data):
    return utils.cari_by_id(TABEL, id_data)


def validasi(isian, id_abaikan=None):
    """Mengembalikan pesan kesalahan, atau None jika data sudah benar."""
    for nama, jenis, rujukan in KOLOM:
        if rujukan is not None and not utils.id_ada(rujukan, isian[nama]):
            return f"{nama} = {isian[nama]} tidak ditemukan di tabel {rujukan}."
    try:
        for baris in utils.muat(TABEL):
            if baris["id"] == id_abaikan:
                continue
            for kombinasi in KOLOM_UNIK:
                sama = all(str(baris[n]).lower() == str(isian[n]).lower() for n in kombinasi)
                if sama:
                    return "Data dengan " + ", ".join(kombinasi) + " tersebut sudah ada."
    except ERROR_DATA:
        return PESAN_DATA_RUSAK
    return None


def tambah(isian):
    kesalahan = validasi(isian)
    if kesalahan:
        return False, kesalahan
    data = utils.muat(TABEL)
    try:
        baris = {"id": utils.id_berikutnya(data)}
        baris.update(isian)
        data.append(baris)
    except ERROR_DATA:
        return False, PESAN_DATA_RUSAK
    if not utils.simpan(TABEL, data):
        return False, "Data gagal disimpan."
    return True, f"Data berhasil ditambahkan dengan ID {baris['id']}."


def ubah(id_data, isian_baru):
    data = utils.muat(TABEL)
    try:
        for baris in data:
            if baris["id"] == id_data:
                gabungan = dict(baris)
                gabungan.update(isian_baru)
                kesalahan = validasi(gabungan, id_data)
                if kesalahan:
                    return False, kesalahan
                baris.update(isian_baru)
                if not utils.simpan(TABEL, data):
                    return False, "Data gagal disimpan."
                return True, "Data berhasil diubah."
    except ERROR_DATA:
        return False, PESAN_DATA_RUSAK
    return False, "ID tidak ditemukan."


def hapus(id_data):
    try:
        if cari_by_id(id_data) is None:
            return False, "ID tidak ditemukan."
        for tabel_lain, kolom in DIPAKAI_OLEH:
            if utils.sedang_dipakai(tabel_lain, kolom, id_data):
                return False, f"Tidak bisa dihapus, masih dipakai di tabel {tabel_lain}."
        data = [baris for baris in utils.muat(TABEL) if baris["id"] != id_data]
    except ERROR_DATA:
        return False, PESAN_DATA_RUSAK
    if not utils.simpan(TABEL, data):
        return False, "Data gagal disimpan."
    return True, "Data berhasil dihapus."