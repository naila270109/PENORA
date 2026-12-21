"""Modul transaksi - view.py: tampilan kasir untuk transaksi penjualan."""
import utils
from Barang import core as Barang_core
from Transaksi_Detail import core as detail_core
from . import core


def _nama_user(id_user):
    user = utils.cari_by_id("user", id_user)
    return user["nama"] if user else "-"


def _keterangan(tabel, id_data):
    baris = utils.cari_by_id(tabel, id_data)
    return baris["keterangan"] if baris else "-"


KOLOM_TABEL = [
    ("ID", "id"),
    ("No. Transaksi", "no_transaksi"),
    ("Tanggal", "tanggal"),
    ("Waktu", "waktu"),
    ("Kasir", lambda t: _nama_user(t["id_user"])),
    ("Total", lambda t: utils.format_rupiah(t["total_transaksi"])),
    ("Diskon", lambda t: utils.format_rupiah(t["total_diskon"])),
    ("Bayar", lambda t: utils.format_rupiah(t["total_bayar"])),
    ("Metode", lambda t: _keterangan("metode_pembayaran", t["id_metode_pembayaran"])),
]


def tampilkan_semua():
    utils.cetak_tabel("Daftar Transaksi", KOLOM_TABEL, core.tampil_semua())


def cetak_struk(id_transaksi):
    transaksi = core.cari_by_id(id_transaksi)
    if transaksi is None:
        print("[!] Transaksi tidak ditemukan.")
        return
    print("\n" + "=" * 46)
    print("          TOKO ATK PENORA".center(46))
    print("=" * 46)
    print(f"No      : {transaksi['no_transaksi']}")
    print(f"Tanggal : {transaksi['tanggal']} {transaksi['waktu']}")
    print(f"Kasir   : {_nama_user(transaksi['id_user'])}")
    print(f"Jenis   : {_keterangan('kategori_penjualan', transaksi['id_kategori_penjualan'])}")
    print("-" * 46)
    for detail in detail_core.tampil_by_transaksi(id_transaksi):
        barang = Barang_core.cari_by_id(detail["id_barang"])
        nama = barang["nama_barang"] if barang else f"Barang #{detail['id_barang']}"
        print(nama)
        rincian = f"  {detail['qty']} x {utils.format_rupiah(detail['harga_jual'])}"
        print(f"{rincian:<26}{utils.format_rupiah(detail['sub_total']):>20}")
    print("-" * 46)
    baris_total = [
        ("Total", transaksi["total_transaksi"]),
        ("Diskon", transaksi["total_diskon"]),
        ("Total bayar", transaksi["total_bayar"]),
        (f"Bayar ({_keterangan('metode_pembayaran', transaksi['id_metode_pembayaran'])})",
         transaksi["uang"]),
    ]
    for label, nilai in baris_total:
        print(f"{label:<26}{utils.format_rupiah(nilai):>20}")
    if transaksi["kembali"] >= 0:
        print(f"{'Kembali':<26}{utils.format_rupiah(transaksi['kembali']):>20}")
    else:
        print(f"{'KURANG':<26}{utils.format_rupiah(-transaksi['kembali']):>20}")
    print("=" * 46)


def _pilih_id(tabel, label):
    utils.tampilkan_rujukan(tabel)
    while True:
        id_pilihan = utils.baca_angka(label, minimal=1)
        if utils.id_ada(tabel, id_pilihan):
            return id_pilihan
        print("[!] ID tidak ditemukan, pilih dari daftar.")


def _isi_keranjang(id_kategori_penjualan):
    """Mengisi keranjang {id_barang: qty} sampai pengguna mengetik 0."""
    keranjang = {}
    daftar = Barang_core.tampil_aktif()
    kolom = [
        ("ID", "id"),
        ("Nama Barang", "nama_barang"),
        ("Satuan", "satuan"),
        ("Harga Jual", lambda b: utils.format_rupiah(
            detail_core.hitung_harga_jual(b["harga_dasar"], id_kategori_penjualan))),
        ("Stok", "stok"),
    ]
    utils.cetak_tabel("Barang Tersedia", kolom, daftar)
    while True:
        id_barang = utils.baca_angka("\nID barang (0 = selesai)", minimal=0)
        if id_barang == 0:
            return keranjang
        qty = utils.baca_angka("Jumlah", minimal=1)
        sementara = dict(keranjang)
        sementara[id_barang] = sementara.get(id_barang, 0) + qty
        item, kesalahan = detail_core.siapkan_item(id_kategori_penjualan, id_barang, sementara[id_barang])
        if kesalahan:
            print("[!] " + kesalahan)
            continue
        keranjang = sementara
        barang = Barang_core.cari_by_id(id_barang)
        print(f"[+] {barang['nama_barang']} x{keranjang[id_barang]} masuk keranjang.")


def transaksi_baru(pengguna):
    print("\n--- Transaksi Baru ---")
    id_kategori = _pilih_id("kategori_penjualan", "Pilih jenis penjualan (ID)")
    keranjang = _isi_keranjang(id_kategori)
    ringkasan, kesalahan = core.hitung_ringkasan(id_kategori, keranjang)
    if kesalahan:
        print("[!] " + kesalahan)
        return
    print(f"\nTotal      : {utils.format_rupiah(ringkasan['total_transaksi'])}")
    print(f"Diskon     : {utils.format_rupiah(ringkasan['total_diskon'])}")
    print(f"Total bayar: {utils.format_rupiah(ringkasan['total_bayar'])}")

    id_metode = _pilih_id("metode_pembayaran", "Pilih metode pembayaran (ID)")
    uang = None
    if core.adalah_tunai(id_metode):
        while True:
            uang = utils.baca_angka("Uang diterima (0 = batalkan)", float, minimal=0)
            if uang == 0:
                print("Transaksi dibatalkan.")
                return
            if uang >= ringkasan["total_bayar"]:
                break
            print("[!] Uang kurang " + utils.format_rupiah(ringkasan["total_bayar"] - uang))
    berhasil, pesan, id_transaksi = core.buat_transaksi(
        pengguna["id"], id_kategori, id_metode, keranjang, uang)
    print(("[OK] " if berhasil else "[!] ") + pesan)
    if berhasil:
        cetak_struk(id_transaksi)


def lihat_struk():
    tampilkan_semua()
    id_transaksi = utils.baca_angka("ID transaksi (0 = batal)", minimal=0)
    if id_transaksi != 0:
        cetak_struk(id_transaksi)


def cari_tanggal():
    tanggal = utils.baca_tanggal("Tanggal transaksi")
    utils.cetak_tabel(f"Transaksi {tanggal}", KOLOM_TABEL, core.tampil_by_tanggal(tanggal))


def ubah_pembayaran():
    tampilkan_semua()
    id_transaksi = utils.baca_angka("ID transaksi (0 = batal)", minimal=0)
    if id_transaksi == 0:
        return
    transaksi = core.cari_by_id(id_transaksi)
    if transaksi is None:
        print("[!] Transaksi tidak ditemukan.")
        return
    id_metode = _pilih_id("metode_pembayaran", "Metode pembayaran baru (ID)")
    uang = None
    if core.adalah_tunai(id_metode):
        uang = utils.baca_angka("Uang diterima", float, minimal=0)
    berhasil, pesan = core.ubah_pembayaran(id_transaksi, id_metode, uang)
    print(("[OK] " if berhasil else "[!] ") + pesan)


def hapus_transaksi():
    tampilkan_semua()
    id_transaksi = utils.baca_angka("ID transaksi yang dibatalkan (0 = batal)", minimal=0)
    if id_transaksi == 0:
        return
    if not utils.baca_bool(f"Yakin batalkan transaksi ID {id_transaksi}?"):
        print("Pembatalan dibatalkan.")
        return
    berhasil, pesan = core.hapus(id_transaksi)
    print(("[OK] " if berhasil else "[!] ") + pesan)


def menu_utama(pengguna):
    pilihan = [
        ("Transaksi baru", lambda: transaksi_baru(pengguna)),
        ("Daftar transaksi", tampilkan_semua),
        ("Cari transaksi per tanggal", cari_tanggal),
        ("Lihat struk", lihat_struk),
    ]
    if utils.adalah_admin(pengguna):
        pilihan += [
            ("Ubah pembayaran", ubah_pembayaran),
            ("Batalkan transaksi", hapus_transaksi),
        ]
    while True:
        try:
            nomor = utils.tampil_menu("Transaksi Penjualan", [teks for teks, _ in pilihan])
        except (KeyboardInterrupt, EOFError):
            print("\n[!] Input dihentikan, kembali ke menu sebelumnya.")
            return
        if nomor == 0:
            return
        if 1 <= nomor <= len(pilihan):
            try:
                pilihan[nomor - 1][1]()
            except (KeyboardInterrupt, EOFError):
                print("\n[!] Dibatalkan, kembali ke menu.")
        else:
            print("[!] Pilihan tidak tersedia.")