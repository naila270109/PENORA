"""Modul transaksi_detail - core.py: barang yang dibeli di tiap transaksi."""
import utils
from Barang import core as Barang_core

TABEL = "transaksi_detail"


def tampil_semua():
    return utils.muat(TABEL)


def cari_by_id(id_detail):
    return utils.cari_by_id(TABEL, id_detail)


def tampil_by_transaksi(id_transaksi):
    return [d for d in utils.muat(TABEL) if d["id_transaksi"] == id_transaksi]


def persen_penjualan(id_kategori_penjualan):
    """Total persen yang ditambahkan ke harga dasar untuk satu kategori penjualan.

    Contoh: Online Order = Target Profit + Biaya Operasional + Komisi Order Online.
    """
    persen_per_id = {p["id"]: p["persen"] for p in utils.muat("kategori_persentase")}
    total = 0
    for aturan in utils.muat("persentase_penjualan"):
        if aturan["id_kategori_penjualan"] == id_kategori_penjualan:
            total += persen_per_id.get(aturan["id_kategori_persentase"], 0)
    return total


def hitung_harga_jual(harga_dasar, id_kategori_penjualan):
    """harga_jual = harga_dasar + persen penjualan, dibulatkan ke ratusan."""
    mentah = harga_dasar * (1 + persen_penjualan(id_kategori_penjualan) / 100)
    return int(mentah / 100 + 0.5) * 100


def siapkan_item(id_kategori_penjualan, id_barang, qty):
    """Memeriksa barang dan menghitung harganya. Tidak mengubah data apa pun.

    Mengembalikan (item, None) jika benar, atau (None, pesan_kesalahan).
    """
    if qty <= 0:
        return None, "Jumlah harus lebih dari 0."
    barang = Barang_core.cari_by_id(id_barang)
    if barang is None:
        return None, f"Barang dengan ID {id_barang} tidak ditemukan."
    if not barang["active"]:
        return None, f"{barang['nama_barang']} sudah tidak dijual."
    if barang["stok"] < qty:
        return None, f"Stok {barang['nama_barang']} tidak cukup (sisa {barang['stok']})."
    harga = hitung_harga_jual(barang["harga_dasar"], id_kategori_penjualan)
    item = {"id_barang": id_barang, "harga_jual": harga, "qty": qty, "sub_total": harga * qty}
    return item, None


def simpan_item(id_transaksi, item):
    """Menyimpan satu baris detail dan mengurangi stok barang."""
    berhasil, pesan = Barang_core.kurangi_stok(item["id_barang"], item["qty"])
    if not berhasil:
        return False, pesan
    data = utils.muat(TABEL)
    baris = {"id": utils.id_berikutnya(data), "id_transaksi": id_transaksi}
    baris.update(item)
    data.append(baris)
    utils.simpan(TABEL, data)
    return True, baris["id"]


def _hitung_ulang_transaksi(id_transaksi):
    # Import di dalam fungsi untuk menghindari import melingkar dengan transaksi.core
    from Transaksi import core as Transaksi_core
    Transaksi_core.hitung_ulang(id_transaksi)


def tambah_item(id_transaksi, id_barang, qty):
    """Menambah barang ke transaksi yang sudah ada."""
    transaksi = utils.cari_by_id("transaksi", id_transaksi)
    if transaksi is None:
        return False, "Transaksi tidak ditemukan."
    for detail in tampil_by_transaksi(id_transaksi):
        if detail["id_barang"] == id_barang:
            return ubah_qty(detail["id"], detail["qty"] + qty)
    item, kesalahan = siapkan_item(transaksi["id_kategori_penjualan"], id_barang, qty)
    if kesalahan:
        return False, kesalahan
    berhasil, hasil = simpan_item(id_transaksi, item)
    if not berhasil:
        return False, hasil
    _hitung_ulang_transaksi(id_transaksi)
    return True, "Barang berhasil ditambahkan ke transaksi."


def ubah_qty(id_detail, qty_baru):
    """Mengubah jumlah beli. Stok barang ikut disesuaikan."""
    if qty_baru <= 0:
        return False, "Jumlah harus lebih dari 0. Untuk menghapus barang, pakai menu hapus."
    data = utils.muat(TABEL)
    for baris in data:
        if baris["id"] == id_detail:
            selisih = qty_baru - baris["qty"]
            if selisih > 0:
                berhasil, pesan = Barang_core.kurangi_stok(baris["id_barang"], selisih)
            elif selisih < 0:
                berhasil, pesan = Barang_core.tambah_stok(baris["id_barang"], -selisih)
            else:
                return True, "Jumlah tidak berubah."
            if not berhasil:
                return False, pesan
            baris["qty"] = qty_baru
            baris["sub_total"] = baris["harga_jual"] * qty_baru
            utils.simpan(TABEL, data)
            _hitung_ulang_transaksi(baris["id_transaksi"])
            return True, "Jumlah barang berhasil diubah."
    return False, "ID detail tidak ditemukan."


def hapus_item(id_detail):
    """Menghapus satu barang dari transaksi dan mengembalikan stoknya."""
    detail = cari_by_id(id_detail)
    if detail is None:
        return False, "ID detail tidak ditemukan."
    if len(tampil_by_transaksi(detail["id_transaksi"])) == 1:
        return False, "Ini barang terakhir di transaksi. Hapus seluruh transaksinya saja."
    Barang_core.tambah_stok(detail["id_barang"], detail["qty"])
    data = [d for d in utils.muat(TABEL) if d["id"] != id_detail]
    utils.simpan(TABEL, data)
    _hitung_ulang_transaksi(detail["id_transaksi"])
    return True, "Barang berhasil dihapus dari transaksi."


def hapus_semua_by_transaksi(id_transaksi):
    """Dipakai saat transaksi dibatalkan: stok semua barang dikembalikan."""
    for detail in tampil_by_transaksi(id_transaksi):
        Barang_core.tambah_stok(detail["id_barang"], detail["qty"])
    data = [d for d in utils.muat(TABEL) if d["id_transaksi"] != id_transaksi]
    utils.simpan(TABEL, data)