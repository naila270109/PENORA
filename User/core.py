"""Modul user - core.py: logika data tabel user."""
import utils

TABEL = "user"

# Daftar kolom: (nama kolom, jenis data, tabel rujukan atau None)
KOLOM = (
    ('id_role', 'int', 'role'),
    ('username', 'teks', None),
    ('password', 'teks', None),
    ('nama', 'teks', None),
)

# Kombinasi kolom yang tidak boleh sama dengan data lain
KOLOM_UNIK = (('username',),)

# Tabel lain yang memakai id tabel ini: (nama tabel, nama kolom)
DIPAKAI_OLEH = (('transaksi', 'id_user'),)


def tampil_semua():
    return utils.muat(TABEL)


def cari_by_id(id_data):
    return utils.cari_by_id(TABEL, id_data)


def validasi(isian, id_abaikan=None):
    """Mengembalikan pesan kesalahan, atau None jika data sudah benar."""
    for nama, jenis, rujukan in KOLOM:
        if rujukan is not None and not utils.id_ada(rujukan, isian[nama]):
            return f"{nama} = {isian[nama]} tidak ditemukan di tabel {rujukan}."
    for baris in utils.muat(TABEL):
        if baris["id"] == id_abaikan:
            continue
        for kombinasi in KOLOM_UNIK:
            sama = all(str(baris[n]).lower() == str(isian[n]).lower() for n in kombinasi)
            if sama:
                return "Data dengan " + ", ".join(kombinasi) + " tersebut sudah ada."
    return None


def tambah(isian):
    kesalahan = validasi(isian)
    if kesalahan:
        return False, kesalahan
    data = utils.muat(TABEL)
    baris = {"id": utils.id_berikutnya(data)}
    baris.update(isian)
    data.append(baris)
    if not utils.simpan(TABEL, data):
        return False, "Data gagal disimpan."
    return True, f"Data berhasil ditambahkan dengan ID {baris['id']}."


def ubah(id_data, isian_baru):
    data = utils.muat(TABEL)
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
    return False, "ID tidak ditemukan."


def hapus(id_data):
    if cari_by_id(id_data) is None:
        return False, "ID tidak ditemukan."
    for tabel_lain, kolom in DIPAKAI_OLEH:
        if utils.sedang_dipakai(tabel_lain, kolom, id_data):
            return False, f"Tidak bisa dihapus, masih dipakai di tabel {tabel_lain}."
    data = [baris for baris in utils.muat(TABEL) if baris["id"] != id_data]
    if not utils.simpan(TABEL, data):
        return False, "Data gagal disimpan."
    return True, "Data berhasil dihapus."


def login(username, password):
    """Mengembalikan data user jika username dan password cocok, selain itu None."""
    for baris in utils.muat(TABEL):
        if baris["username"] == username and baris["password"] == password:
            return baris
    return None
