"""Kasir Toko ATK PENORA - titik masuk program (login)."""
import utils
import menu_utama
from User import core as user_core

MAKS_PERCOBAAN = 3


def login():
    """Meminta username dan password, maksimal 3 kali percobaan."""
    print("-" * 40)
    print("      Program Kasir Toko ATK PENORA")
    print("-" * 40)
    for sisa in range(MAKS_PERCOBAAN, 0, -1):
        username = utils.baca_teks("Username")
        password = utils.baca_teks("Password")
        pengguna = user_core.login(username, password)
        if pengguna is not None:
            print(f"\nSelamat datang, {pengguna['nama']}!")
            return pengguna
        print(f"[!] Username atau password salah. Sisa percobaan: {sisa - 1}")
    return None


def main():
    try:
        pengguna = login()
        if pengguna is None:
            print("Login gagal, program ditutup.")
            return
        menu_utama.jalankan(pengguna)
    except (KeyboardInterrupt, EOFError):
        print("\nProgram dihentikan oleh pengguna.")


if __name__ == "__main__":
    main()