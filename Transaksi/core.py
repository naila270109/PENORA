"""Modul transaksi - core.py: data struk, diskon, pembayaran, dan laba kotor."""
import datetime

import utils
from Transaksi_Detail import core as detail_core

TABEL = "transaksi"

# Kode singkat untuk nomor transaksi, contoh TR-BL-20261210-001
KODE_PENJUALAN = {"Beli Langsung": "BL", "Grosir": "GR", "Online Order": "OL"}


def tampil_semua():
    return utils.muat(TABEL)


def cari_by_id(id_transaksi):
    return utils.cari_by_id(TABEL, id_transaksi)


def tampil_by_tanggal(tanggal):
    return [t for t in utils.muat(TABEL) if t["tanggal"] == tanggal]


def buat_nomor(id_transaksi, tanggal, id_kategori_penjualan):
    kategori = utils.cari_by_id("kategori_penjualan", id_kategori_penjualan)
    keterangan = kategori["keterangan"] if kategori else "XX"
    kode = KODE_PENJUALAN.get(keterangan, keterangan[:2].upper())
    return f"TR-{kode}-{tanggal.replace('-', '')}-{id_transaksi:03d}"


def adalah_tunai(id_metode_pembayaran):
    metode = utils.cari_by_id("metode_pembayaran", id_metode_pembayaran)
    return metode is not None and metode["keterangan"].lower() == "tunai"


def hitung_diskon(total_transaksi):
    """Diskon struk: total > minimal_belanja mendapat diskon persen (aturan aktif)."""
    diskon_terbesar = 0
    for aturan in utils.muat("diskon"):
        try:
            if aturan["active"] and total_transaksi > aturan["minimal_belanja"]:
                nominal = total_transaksi * aturan["persen"] / 100
                diskon_terbesar = max(diskon_terbesar, nominal)
        except (KeyError, TypeError):
            print("[!] Aturan diskon tidak lengkap, dilewati.")
    return round(diskon_terbesar, 2)


def hitung_laba_kotor(total_bayar, id_metode_pembayaran):
    """Laba kotor = total bayar dikurangi potongan biaya metode pembayaran."""
    metode = utils.cari_by_id("metode_pembayaran", id_metode_pembayaran)
    beban = metode["beban_persen"] if metode else 0
    return round(total_bayar - total_bayar * beban / 100, 2)


def hitung_ringkasan(id_kategori_penjualan, keranjang):
    """Menghitung total keranjang {id_barang: qty} tanpa menyimpan apa pun.

    Mengembalikan (ringkasan, None) atau (None, pesan_kesalahan).
    """
    if not keranjang:
        return None, "Keranjang masih kosong."
    daftar_item = []
    total = 0
    for id_barang, qty in keranjang.items():
        item, kesalahan = detail_core.siapkan_item(id_kategori_penjualan, id_barang, qty)
        if kesalahan:
            return None, kesalahan
        daftar_item.append(item)
        total += item["sub_total"]
    total_diskon = hitung_diskon(total)
    ringkasan = {
        "items": daftar_item,
        "total_transaksi": total,
        "total_diskon": total_diskon,
        "total_bayar": total - total_diskon,
    }
    return ringkasan, None


def _hitung_pembayaran(total_transaksi, id_metode_pembayaran, uang, izinkan_kurang=False):
    """Menghitung diskon, total bayar, kembalian, dan laba kotor."""
    total_diskon = hitung_diskon(total_transaksi)
    total_bayar = total_transaksi - total_diskon
    if adalah_tunai(id_metode_pembayaran):
        if uang is None:
            return None, "Metode tunai membutuhkan jumlah uang."
        if uang < total_bayar and not izinkan_kurang:
            kurang = utils.format_rupiah(total_bayar - uang)
            return None, f"Uang kurang {kurang}."
    else:
        uang = total_bayar
    return {
        "total_transaksi": total_transaksi,
        "total_diskon": total_diskon,
        "total_bayar": total_bayar,
        "uang": uang,
        "kembali": round(uang - total_bayar, 2),
        "laba_kotor": hitung_laba_kotor(total_bayar, id_metode_pembayaran),
    }, None


def buat_transaksi(id_user, id_kategori_penjualan, id_metode_pembayaran, keranjang, uang=None):
    """Menyimpan transaksi baru beserta detailnya. Mengembalikan (berhasil, pesan, id)."""
    if not utils.id_ada("user", id_user):
        return False, "User tidak ditemukan.", None
    if not utils.id_ada("kategori_penjualan", id_kategori_penjualan):
        return False, "Kategori penjualan tidak ditemukan.", None
    if not utils.id_ada("metode_pembayaran", id_metode_pembayaran):
        return False, "Metode pembayaran tidak ditemukan.", None
    ringkasan, kesalahan = hitung_ringkasan(id_kategori_penjualan, keranjang)
    if kesalahan:
        return False, kesalahan, None
    pembayaran, kesalahan = _hitung_pembayaran(
        ringkasan["total_transaksi"], id_metode_pembayaran, uang)
    if kesalahan:
        return False, kesalahan, None

    sekarang = datetime.datetime.now()
    tanggal = sekarang.strftime("%Y-%m-%d")
    data = utils.muat(TABEL)
    id_baru = utils.id_berikutnya(data)
    baris = {
        "id": id_baru,
        "no_transaksi": buat_nomor(id_baru, tanggal, id_kategori_penjualan),
        "tanggal": tanggal,
        "waktu": sekarang.strftime("%H:%M"),
        "id_user": id_user,
        "id_kategori_penjualan": id_kategori_penjualan,
        "total_transaksi": pembayaran["total_transaksi"],
        "total_diskon": pembayaran["total_diskon"],
        "total_bayar": pembayaran["total_bayar"],
        "id_metode_pembayaran": id_metode_pembayaran,
        "uang": pembayaran["uang"],
        "kembali": pembayaran["kembali"],
        "laba_kotor": pembayaran["laba_kotor"],
    }
    data.append(baris)
    if not utils.simpan(TABEL, data):
        return False, "Transaksi gagal disimpan.", None
    for item in ringkasan["items"]:
        detail_core.simpan_item(id_baru, item)
    return True, f"Transaksi {baris['no_transaksi']} berhasil disimpan.", id_baru


def hitung_ulang(id_transaksi):
    """Menghitung ulang total transaksi setelah detail berubah."""
    data = utils.muat(TABEL)
    for baris in data:
        if baris["id"] == id_transaksi:
            total = sum(d["sub_total"] for d in detail_core.tampil_by_transaksi(id_transaksi))
            hasil, _ = _hitung_pembayaran(
                total, baris["id_metode_pembayaran"], baris["uang"], izinkan_kurang=True)
            baris.update(hasil)
            utils.simpan(TABEL, data)
            return True
    return False


def ubah_pembayaran(id_transaksi, id_metode_pembayaran, uang=None):
    transaksi = cari_by_id(id_transaksi)
    if transaksi is None:
        return False, "Transaksi tidak ditemukan."
    if not utils.id_ada("metode_pembayaran", id_metode_pembayaran):
        return False, "Metode pembayaran tidak ditemukan."
    pembayaran, kesalahan = _hitung_pembayaran(
        transaksi["total_transaksi"], id_metode_pembayaran, uang)
    if kesalahan:
        return False, kesalahan
    data = utils.muat(TABEL)
    for baris in data:
        if baris["id"] == id_transaksi:
            baris["id_metode_pembayaran"] = id_metode_pembayaran
            baris.update(pembayaran)
    utils.simpan(TABEL, data)
    return True, "Pembayaran transaksi berhasil diubah."


def hapus(id_transaksi):
    """Membatalkan transaksi: stok barang dikembalikan, detail ikut dihapus."""
    if cari_by_id(id_transaksi) is None:
        return False, "Transaksi tidak ditemukan."
    detail_core.hapus_semua_by_transaksi(id_transaksi)
    data = [t for t in utils.muat(TABEL) if t["id"] != id_transaksi]
    utils.simpan(TABEL, data)
    return True, "Transaksi dibatalkan dan stok barang dikembalikan."