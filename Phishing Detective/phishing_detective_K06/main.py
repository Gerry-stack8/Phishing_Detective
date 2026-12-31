"""Program utama Phishing Detective berbasis terminal (CLI).

Alur program (sesuai panduan dosen):
    scenario  -> pesan dummy dibaca dari scenarios.json (atau diketik sendiri)
    decision  -> pengguna memilih / mengetik pesan yang mau diperiksa
    indicator -> Skenario.py mencari frasa mencurigakan di dalam pesan
    algorithm -> bobot frasa dijumlahkan menjadi skor, lalu jadi status
    feedback  -> skor, status, alasan, dan rekomendasi ditampilkan
"""

import json
import os

# analisis_detail() adalah fungsi di Skenario.py yang menghitung skor.
from Skenario import analisis_detail
# Fungsi log (kode pseudonim + hasil.csv) ada di log_hasil.py, dipakai bersama web.
from log_hasil import baca_riwayat, buat_kode_pengguna, tulis_hasil

# Lokasi file dibuat relatif terhadap folder program ini, supaya program
# tetap jalan walaupun dijalankan dari folder lain.
FOLDER_PROGRAM = os.path.dirname(os.path.abspath(__file__))
FILE_SKENARIO = os.path.join(FOLDER_PROGRAM, "scenarios.json")


# ----------------------------------------------------------------------
# 1. SKENARIO
# ----------------------------------------------------------------------
def baca_skenario():
    """Membaca daftar pesan dummy dari scenarios.json.

    Hasilnya berupa list, misalnya:
    [{"id": 1, "judul": "Pesan normal", "pesan": "Halo ..."}, ...]
    Hanya skenario yang punya id, judul, dan pesan yang dipakai. Kalau file
    hilang atau rusak, kembalikan list kosong (program tidak crash).
    """
    try:
        with open(FILE_SKENARIO, "r", encoding="utf-8") as file:
            data = json.load(file)
        return [s for s in data
                if isinstance(s, dict) and {"id", "judul", "pesan"} <= s.keys()
                and isinstance(s["pesan"], str)]
    except FileNotFoundError:
        print("File scenarios.json tidak ditemukan.")
    except (ValueError, TypeError):
        print("Isi scenarios.json rusak (format JSON salah).")
    return []


def baca_pilihan(teks, jumlah):
    """Mengubah ketikan pengguna menjadi nomor yang valid (1 sampai jumlah).

    Kalau tidak valid (kosong, huruf, atau di luar rentang), muncul ValueError.
    """
    teks = teks.strip()
    if not teks.isdigit() or not 1 <= int(teks) <= jumlah:
        raise ValueError(f"pilih nomor 1-{jumlah}")
    return int(teks)


# ----------------------------------------------------------------------
# 2. FEEDBACK
# ----------------------------------------------------------------------
def tampilkan_feedback(hasil):
    """Menampilkan skor, status, alasan, dan rekomendasi ke terminal."""
    print("\n" + "=" * 55)
    print("HASIL ANALISIS")
    print("=" * 55)
    print(f"Skor risiko : {hasil['skor']}/100")
    print(f"Status      : {hasil['status']}")

    print("\nAlasan (indikator yang ditemukan):")
    if not hasil["alasan"]:
        print("  - Tidak ada indikator yang ditemukan.")
    for item in hasil["alasan"]:
        print(f"  - {item['kata_kunci']} (+{item['bobot']}) [{item['kategori']}]")

    print("\nRekomendasi:")
    print(f"  {hasil['rekomendasi']}")
    print("=" * 55)


# ----------------------------------------------------------------------
# 3. LOG HASIL (hasil.csv, anonim) -> fungsi ada di log_hasil.py
# ----------------------------------------------------------------------
def tampilkan_riwayat():
    """Menampilkan maksimal 10 baris terakhir dari hasil.csv."""
    baris_riwayat = baca_riwayat(10)
    if not baris_riwayat:
        print("Belum ada riwayat analisis.")
        return

    print("\nRIWAYAT ANALISIS (maksimal 10 terakhir)")
    print("  kode,waktu,sumber,skenario,skor,kategori")
    for baris in baris_riwayat:
        print("  " + baris)


# ----------------------------------------------------------------------
# 4. PROSES UTAMA
# ----------------------------------------------------------------------
def minta_tebakan():
    """Meminta keputusan pengguna sebelum hasil ditampilkan."""
    pilihan = ["AMAN", "WASPADA", "BERBAHAYA"]
    while True:
        jawab = input("Menurutmu? 1=AMAN 2=WASPADA 3=BERBAHAYA: ")
        try:
            return pilihan[baca_pilihan(jawab, len(pilihan)) - 1]
        except ValueError as error:
            print(f"Pilihan tidak valid: {error}")


def proses_pesan(pesan, id_skenario, kode):
    """Memeriksa satu pesan, menampilkan feedback, lalu mencatat hasilnya."""
    if not pesan.strip():
        print("Pesan masih kosong. Silakan coba lagi.")
        return

    tebakan = minta_tebakan()
    hasil = analisis_detail(pesan)
    tampilkan_feedback(hasil)
    if tebakan == hasil["status"]:
        print(f"Tebakanmu TEPAT: {tebakan}. Baca alasannya di atas.")
    else:
        print(f"Tebakanmu {tebakan}, hasil sistem {hasil['status']}. Cek alasan di atas.")
    tulis_hasil(kode, "terminal", id_skenario, pesan, hasil, tebakan)
    print(f"Hasil dicatat di hasil.csv dengan kode {kode} (pesan simulasi ikut dicatat).")


def pilih_skenario(kode):
    """Menampilkan daftar skenario, meminta nomor, lalu memprosesnya."""
    daftar = baca_skenario()
    if not daftar:
        return

    print("\nDAFTAR SKENARIO (semua pesan hanya simulasi)")
    for nomor, skenario in enumerate(daftar, start=1):
        # Judul tidak ditampilkan supaya jawaban tidak bocor sebelum menebak.
        print(f"  {nomor}. Pesan simulasi {nomor}")

    try:
        nomor = baca_pilihan(input("Pilih nomor skenario: "), len(daftar))
    except ValueError as error:
        print(f"Pilihan tidak valid: {error}")
        return

    skenario = daftar[nomor - 1]
    print(f"\nPesan: {skenario['pesan']}")
    proses_pesan(skenario["pesan"], f"S{skenario['id']}", kode)


def tampilkan_menu():
    """Menampilkan pilihan menu utama."""
    print("\nMenu:")
    print("[1] Pilih skenario pesan (dari scenarios.json)")
    print("[2] Ketik pesan simulasi sendiri")
    print("[3] Lihat riwayat hasil")
    print("[0] Keluar")


def main():
    """Menjalankan program sampai pengguna memilih keluar."""
    kode = buat_kode_pengguna()  # (1) satu kode untuk satu kali program dijalankan

    print("=== PHISHING DETECTIVE ===")
    print("PERINGATAN: Gunakan pesan SIMULASI saja.")
    print("Jangan masukkan password, OTP, PIN, atau data pribadi asli.")
    print(f"Kode pengguna kamu: {kode}")

    while True:
        tampilkan_menu()                          # (2)
        pilihan = input("Pilih menu: ").strip()   # (3)

        if pilihan == "1":                        # (4)
            pilih_skenario(kode)
        elif pilihan == "2":                      # (5)
            pesan = input("Masukkan teks pesan simulasi: ")
            proses_pesan(pesan, "BEBAS", kode)
        elif pilihan == "3":                      # (6)
            tampilkan_riwayat()
        elif pilihan == "0":                      # (7)
            print("Terima kasih. Tetap waspada!")
            break
        else:                                     # (8)
            print("Pilihan tidak valid. Silakan pilih kembali.")


# Bagian ini menjalankan main() hanya saat file dibuka langsung (python main.py).
if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):   # Ctrl+C atau Ctrl+D
        print("\nProgram dihentikan.")
    except OSError as error:                # contoh: hasil.csv terkunci
        print(f"Berkas tidak bisa dibaca/ditulis: {type(error).__name__}")
