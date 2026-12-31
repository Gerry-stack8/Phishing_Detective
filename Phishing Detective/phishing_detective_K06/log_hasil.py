"""Modul log hasil Phishing Detective (dipakai oleh terminal dan web).

Tugas modul ini:
    1. membuat kode pseudonim pengguna (P01, P02, ...)
    2. menulis satu baris hasil ke hasil.csv setiap kali ada analisis
    3. membaca riwayat dan membuat ringkasan untuk laporan

Privasi: identitas asli pengguna TIDAK pernah disimpan (hanya kode P01, P02, ...).
Isi pesan simulasi ikut dicatat, jadi pengguna diminta memakai pesan SIMULASI saja.
Kolom hasil.csv: kode, waktu, sumber, skenario, pesan, skor, kategori
"""

import csv
import os
import re
import threading
from collections import Counter
from datetime import datetime

FOLDER_PROGRAM = os.path.dirname(os.path.abspath(__file__))
FILE_HASIL = os.path.join(FOLDER_PROGRAM, "hasil.csv")
KOLOM_HASIL = ["kode", "waktu", "sumber", "skenario", "pesan", "skor", "kategori", "tebakan", "tepat"]
PILIHAN_TEBAKAN = ("AMAN", "WASPADA", "BERBAHAYA")
BATAS_PESAN = 500   # pesan lebih panjang dari ini dipotong saat dicatat

POLA_KODE = re.compile(r"^P\d{2,}$")   # contoh sah: P01, P12, P105

# Kunci (lock) mencegah dua pengguna web menulis/mengambil kode di saat yang sama.
_kunci = threading.Lock()
_kode_dipesan = set()   # kode yang sudah dibagikan tapi belum tentu tertulis di CSV


def kode_valid(kode):
    """True kalau kode berbentuk P01, P02, dst. (mencegah isian aneh masuk ke CSV)."""
    return isinstance(kode, str) and POLA_KODE.match(kode) is not None


def _baca_semua_baris():
    """Membaca seluruh baris hasil.csv sebagai list dictionary."""
    if not os.path.exists(FILE_HASIL):
        return []
    with open(FILE_HASIL, "r", encoding="utf-8-sig", newline="") as file:
        return list(csv.DictReader(file))


def _migrasi_jika_perlu():
    """Kalau hasil.csv masih berformat lama (kolom beda), simpan sebagai cadangan.

    File lama diganti namanya jadi hasil_lama_<waktu>.csv (tidak dihapus),
    lalu hasil.csv baru dibuat otomatis dengan kolom yang benar.
    """
    if not os.path.exists(FILE_HASIL):
        return
    with open(FILE_HASIL, "r", encoding="utf-8-sig", newline="") as file:
        judul = file.readline().strip()
    if judul == ",".join(KOLOM_HASIL):
        return
    stempel = datetime.now().strftime("%Y%m%d_%H%M%S")
    cadangan = os.path.join(os.path.dirname(FILE_HASIL), f"hasil_lama_{stempel}.csv")
    try:
        baris_lama = _baca_semua_baris()
        os.rename(FILE_HASIL, cadangan)      # file lama tetap disimpan
        if judul == ",".join(KOLOM_HASIL[:-2]):
            # Hanya kurang kolom tebakan: data lama disalin ke file baru.
            with open(FILE_HASIL, "w", encoding="utf-8", newline="") as file:
                penulis = csv.DictWriter(file, KOLOM_HASIL, restval="",
                                         extrasaction="ignore", lineterminator="\n")
                penulis.writeheader()
                penulis.writerows(baris_lama)
    except OSError:
        pass      # misalnya di Vercel (read-only): web tetap harus bisa dibuka


def bersihkan_pesan(pesan):
    """Merapikan pesan sebelum ditulis ke CSV.

    - baris baru/tab diubah jadi spasi (satu pesan = satu baris CSV)
    - dipotong kalau terlalu panjang
    - kalau diawali = + - @ diberi tanda ' di depan, supaya Excel tidak
      menganggapnya rumus (celah keamanan yang disebut CSV injection)
    """
    teks = " ".join(str(pesan).split())[:BATAS_PESAN]
    if teks[:1] in ("=", "+", "-", "@"):
        teks = "'" + teks
    return teks


def buat_kode_pengguna():
    """Membuat kode pseudonim berikutnya yang belum pernah dipakai."""
    with _kunci:
        terpakai = {baris["kode"] for baris in _baca_semua_baris()} | _kode_dipesan
        angka = [int(k[1:]) for k in terpakai if kode_valid(k)]
        kode = f"P{(max(angka) if angka else 0) + 1:02d}"
        _kode_dipesan.add(kode)
        return kode


def tulis_hasil(kode, sumber, id_skenario, pesan, hasil, tebakan=""):
    """Menambahkan satu baris ke hasil.csv.

    sumber = "terminal" atau "web"; id_skenario = "S1".."S8" atau "BEBAS".
    """
    with _kunci:
        file_baru = not os.path.exists(FILE_HASIL)
        with open(FILE_HASIL, "a", encoding="utf-8", newline="") as file:
            # lineterminator="\n" = akhir baris gaya Linux, supaya grep/cat bersih
            penulis = csv.writer(file, lineterminator="\n")
            if file_baru:
                penulis.writerow(KOLOM_HASIL)   # judul kolom hanya sekali
            penulis.writerow([
                kode,
                datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                sumber,
                id_skenario,
                bersihkan_pesan(pesan),
                hasil["skor"],
                hasil["status"],
                tebakan,
                int(tebakan == hasil["status"]) if tebakan else "",
            ])


def baca_riwayat(maksimal=10):
    """Mengembalikan maksimal N baris terakhir sebagai list teks (untuk dicetak).

    Kolom pesan sengaja tidak ikut dicetak supaya tampilan terminal tetap rapi;
    isi lengkapnya bisa dilihat di hasil.csv.
    """
    kolom = [k for k in KOLOM_HASIL if k != "pesan"]
    baris = _baca_semua_baris()[-maksimal:]
    return [",".join(str(b[k]) for k in kolom) for b in baris]


def ringkasan():
    """Ringkasan hasil terkumpul: jumlah pengguna, analisis, dan sebaran status."""
    # Baris rusak (kolom kurang atau skor bukan angka) dilewati, bukan bikin crash.
    baris = [b for b in _baca_semua_baris()
             if str(b.get("skor", "")).isdecimal() and b.get("kategori") and b.get("sumber")]
    pengguna = {b["kode"] for b in baris}
    status = Counter(b["kategori"] for b in baris)
    skor = [int(b["skor"]) for b in baris]
    ditebak = [b for b in baris if b.get("tepat") in ("0", "1")]
    return {
        "jumlah_tebakan": len(ditebak),
        "tebakan_tepat": sum(b["tepat"] == "1" for b in ditebak),
        "keliru_per_skenario": dict(Counter(
            b["skenario"] for b in ditebak if b["tepat"] == "0")),
        "jumlah_pengguna": len(pengguna),
        "jumlah_analisis": len(baris),
        "sebaran_status": dict(status),
        "rata_rata_skor": round(sum(skor) / len(skor), 1) if skor else 0,
        "per_sumber": dict(Counter(b["sumber"] for b in baris)),
    }


_migrasi_jika_perlu()   # dijalankan sekali saat modul dibuka


if __name__ == "__main__":
    # Jalankan:  python3 log_hasil.py   -> ringkasan untuk laporan
    r = ringkasan()
    print("RINGKASAN HASIL USER TESTING")
    print(f"Jumlah pengguna (kode berbeda): {r['jumlah_pengguna']}")
    print(f"Jumlah analisis tercatat      : {r['jumlah_analisis']}")
    print(f"Rata-rata skor                : {r['rata_rata_skor']}")
    print(f"Sebaran status                : {r['sebaran_status']}")
    print(f"Per sumber                    : {r['per_sumber']}")
    print(f"Tebakan tepat                 : {r['tebakan_tepat']} dari {r['jumlah_tebakan']}")
    print(f"Sering keliru (per skenario)  : {r['keliru_per_skenario']}")
    if r["jumlah_pengguna"] < 10:
        print(f"Catatan: baru {r['jumlah_pengguna']} pengguna, target minimal 10 di luar kelompok.")
