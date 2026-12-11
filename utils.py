"""Fungsi bantu bersama: penyimpanan JSON, input yang aman, dan tampilan tabel."""
import datetime
import json
import os

FOLDER_DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")


# ---------------------------------------------------------------------------
# Penyimpanan data (file JSON)
# ---------------------------------------------------------------------------
def lokasi_file(nama_tabel):
    return os.path.join(FOLDER_DATA, nama_tabel + ".json")


def muat(nama_tabel):
    """Membaca isi file JSON sebuah tabel dan mengembalikannya sebagai list."""
    try:
        with open(lokasi_file(nama_tabel), "r", encoding="utf-8") as berkas:
            return json.load(berkas)
    except FileNotFoundError:
        return []
    except json.JSONDecodeError:
        print(f"[!] File {nama_tabel}.json rusak, dibaca sebagai data kosong.")
        try:
            os.replace(lokasi_file(nama_tabel), lokasi_file(nama_tabel) + ".rusak")
        except OSError:
            pass
        return []


def simpan(nama_tabel, data):
    """Menulis list data ke file JSON. Mengembalikan True jika berhasil."""
    try:
        os.makedirs(FOLDER_DATA, exist_ok=True)
        with open(lokasi_file(nama_tabel), "w", encoding="utf-8") as berkas:
            json.dump(data, berkas, indent=2, ensure_ascii=False)
        return True
    except OSError as error:
        print(f"[!] Gagal menyimpan {nama_tabel}.json: {error}")
        return False


def cari_by_id(nama_tabel, id_data):
    for baris in muat(nama_tabel):
        if baris["id"] == id_data:
            return baris
    return None


def id_ada(nama_tabel, id_data):
    return cari_by_id(nama_tabel, id_data) is not None


def sedang_dipakai(nama_tabel, kolom, nilai):
    """True jika ada baris di nama_tabel yang kolomnya bernilai `nilai`."""
    for baris in muat(nama_tabel):
        if baris.get(kolom) == nilai:
            return True
    return False


def id_berikutnya(data):
    return max((baris["id"] for baris in data), default=0) + 1


def adalah_admin(pengguna):
    if pengguna is None:
        return False
    role = cari_by_id("role", pengguna["id_role"])
    return role is not None and role["nama_role"].lower() == "admin"


# ---------------------------------------------------------------------------
# Input dari pengguna
# ---------------------------------------------------------------------------
def baca_teks(label, bawaan=None, boleh_kosong=False):
    while True:
        petunjuk = f" [{bawaan}]" if bawaan not in (None, "") else ""
        isi = input(f"{label}{petunjuk}: ").strip()
        if isi == "" and bawaan is not None:
            return bawaan
        if isi == "" and not boleh_kosong:
            print("[!] Tidak boleh kosong.")
            continue
        return isi


def baca_angka(label, jenis=int, bawaan=None, minimal=None):
    while True:
        petunjuk = f" [{bawaan}]" if bawaan is not None else ""
        isi = input(f"{label}{petunjuk}: ").strip().replace(",", ".")
        if isi == "" and bawaan is not None:
            return bawaan
        try:
            nilai = jenis(isi)
        except ValueError:
            print("[!] Masukkan angka yang valid.")
            continue
        if minimal is not None and nilai < minimal:
            print(f"[!] Nilai minimal {minimal}.")
            continue
        return nilai


def baca_bool(label, bawaan=None):
    ya = {"y", "ya", "1", "true"}
    tidak = {"t", "tidak", "n", "0", "false"}
    while True:
        petunjuk = ""
        if bawaan is not None:
            petunjuk = " [y]" if bawaan else " [t]"
        isi = input(f"{label} (y/t){petunjuk}: ").strip().lower()
        if isi == "" and bawaan is not None:
            return bawaan
        if isi in ya:
            return True
        if isi in tidak:
            return False
        print("[!] Jawab dengan y atau t.")


def baca_tanggal(label, bawaan=None):
    while True:
        petunjuk = f" [{bawaan}]" if bawaan else ""
        isi = input(f"{label} (YYYY-MM-DD){petunjuk}: ").strip()
        if isi == "" and bawaan:
            return bawaan
        try:
            return datetime.datetime.strptime(isi, "%Y-%m-%d").strftime("%Y-%m-%d")
        except ValueError:
            print("[!] Format tanggal harus YYYY-MM-DD, contoh 2026-12-10.")


def baca_nilai(label, jenis, bawaan=None):
    """Memilih fungsi input sesuai jenis data kolom."""
    if jenis == "int":
        return baca_angka(label, int, bawaan, minimal=0)
    if jenis == "float":
        return baca_angka(label, float, bawaan, minimal=0)
    if jenis == "bool":
        return baca_bool(label, bawaan)
    return baca_teks(label, bawaan)


def jeda():
    input("\nTekan Enter untuk melanjutkan...")


# ---------------------------------------------------------------------------
# Tampilan
# ---------------------------------------------------------------------------
def format_rupiah(angka):
    bulat = round(angka, 2)
    if bulat == int(bulat):
        teks = f"{int(bulat):,}"
    else:
        teks = f"{bulat:,.2f}"
    teks = teks.replace(",", "X").replace(".", ",").replace("X", ".")
    return "Rp" + teks


def _tampil(nilai):
    if isinstance(nilai, bool):
        return "Ya" if nilai else "Tidak"
    if nilai is None:
        return "-"
    return str(nilai)


def cetak_tabel(judul, kolom, baris):
    """kolom: list (judul_kolom, nama_key atau fungsi). baris: list dict."""
    print(f"\n=== {judul} ===")
    if not baris:
        print("(data kosong)")
        return
    isi = []
    for item in baris:
        isi.append([
            _tampil(ambil(item) if callable(ambil) else item.get(ambil))
            for _, ambil in kolom
        ])
    lebar = []
    for i, (judul_kolom, _) in enumerate(kolom):
        lebar.append(max(len(judul_kolom), max(len(r[i]) for r in isi)))
    garis = "+-" + "-+-".join("-" * w for w in lebar) + "-+"
    print(garis)
    print("| " + " | ".join(k[0].ljust(w) for k, w in zip(kolom, lebar)) + " |")
    print(garis)
    for r in isi:
        print("| " + " | ".join(teks.ljust(w) for teks, w in zip(r, lebar)) + " |")
    print(garis)


def tampilkan_rujukan(nama_tabel):
    """Menampilkan daftar pilihan id dari tabel lain (untuk mengisi foreign key)."""
    print(f"Pilihan {nama_tabel}:")
    for baris in muat(nama_tabel):
        label = ""
        for kolom, nilai in baris.items():
            if kolom not in ("id", "password") and isinstance(nilai, str):
                label = nilai
                break
        print(f"  {baris['id']}. {label}")


def tampil_menu(judul, pilihan, teks_nol="Kembali"):
    """Menampilkan menu bernomor dan mengembalikan nomor pilihan pengguna."""
    print("\n" + "-" * 40)
    print(f"  {judul}")
    print("-" * 40)
    for nomor, teks in enumerate(pilihan, start=1):
        print(f"{nomor}. {teks}")
    print(f"0. {teks_nol}")
    return baca_angka("\nMasukkan pilihan Anda", minimal=0)
