"""Modul barang - core.py: logika data tabel barang."""
import utils

TABEL = "barang"

# Daftar kolom: (nama kolom, jenis data, tabel rujukan atau None)
KOLOM = (
    ("id_kategori", "int", "kategori"),
    ("nama_barang", "teks", None),
    ("deskripsi", "teks", None),
    ("satuan", "teks", None),
    ("harga_dasar", "int", None),
    ("stok", "int", None),
    ("best_seller", "bool", None),
    ("active", "bool", None),
)


def tampil_semua():
    return utils.muat(TABEL)


def tampil_aktif():
    return [barang for barang in utils.muat(TABEL) if barang["active"]]


def cari_by_id(id_barang):
    return utils.cari_by_id(TABEL, id_barang)


def cari_nama(kata_kunci):
    kata = kata_kunci.lower()
    return [b for b in utils.muat(TABEL) if kata in b["nama_barang"].lower()]


def stok_menipis(batas=10):
    return [b for b in tampil_aktif() if b["stok"] <= batas]


def validasi(isian, id_abaikan=None):
    """Mengembalikan pesan kesalahan, atau None jika data sudah benar."""
    if not utils.id_ada("kategori", isian["id_kategori"]):
        return f"Kategori dengan ID {isian['id_kategori']} tidak ditemukan."
    if isian["harga_dasar"] < 0 or isian["stok"] < 0:
        return "Harga dasar dan stok tidak boleh negatif."
    for barang in utils.muat(TABEL):
        if barang["id"] != id_abaikan and \
                barang["nama_barang"].lower() == isian["nama_barang"].lower():
            return "Nama barang tersebut sudah ada."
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
    return True, f"Barang berhasil ditambahkan dengan ID {baris['id']}."


def ubah(id_barang, isian_baru):
    data = utils.muat(TABEL)
    for baris in data:
        if baris["id"] == id_barang:
            gabungan = dict(baris)
            gabungan.update(isian_baru)
            kesalahan = validasi(gabungan, id_barang)
            if kesalahan:
                return False, kesalahan
            baris.update(isian_baru)
            if not utils.simpan(TABEL, data):
                return False, "Data gagal disimpan."
            return True, "Barang berhasil diubah."
    return False, "ID barang tidak ditemukan."


def hapus(id_barang):
    if cari_by_id(id_barang) is None:
        return False, "ID barang tidak ditemukan."
    if utils.sedang_dipakai("transaksi_detail", "id_barang", id_barang):
        return False, ("Barang sudah pernah terjual sehingga tidak bisa dihapus. "
                       "Nonaktifkan lewat menu Ubah (active = t).")
    data = [b for b in utils.muat(TABEL) if b["id"] != id_barang]
    if not utils.simpan(TABEL, data):
        return False, "Data gagal disimpan."
    return True, "Barang berhasil dihapus."


def tambah_stok(id_barang, jumlah):
    """Menambah stok (restok, atau pengembalian stok saat transaksi dibatalkan)."""
    if jumlah <= 0:
        return False, "Jumlah harus lebih dari 0."
    data = utils.muat(TABEL)
    for baris in data:
        if baris["id"] == id_barang:
            baris["stok"] += jumlah
            utils.simpan(TABEL, data)
            return True, f"Stok {baris['nama_barang']} sekarang {baris['stok']}."
    return False, "ID barang tidak ditemukan."


def kurangi_stok(id_barang, jumlah):
    """Mengurangi stok saat barang terjual. Tidak boleh sampai minus."""
    if jumlah <= 0:
        return False, "Jumlah harus lebih dari 0."
    data = utils.muat(TABEL)
    for baris in data:
        if baris["id"] == id_barang:
            if baris["stok"] < jumlah:
                return False, f"Stok {baris['nama_barang']} tidak cukup (sisa {baris['stok']})."
            baris["stok"] -= jumlah
            utils.simpan(TABEL, data)
            return True, f"Stok {baris['nama_barang']} sekarang {baris['stok']}."
    return False, "ID barang tidak ditemukan."