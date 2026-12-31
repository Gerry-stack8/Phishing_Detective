"""Uji otomatis Phishing Detective. Jalankan: python3 test_phishing.py

Memakai berkas sementara, jadi hasil.csv asli dan database tidak disentuh.
"""
import os
import tempfile

import log_hasil
import main
from Skenario import analisis_detail


def cek(pesan, skor, status):
    hasil = analisis_detail(pesan)
    assert (hasil["skor"], hasil["status"]) == (skor, status), (
        f"{pesan[:60]!r}: harap {skor} {status}, dapat {hasil['skor']} {hasil['status']}")


def uji_normal():
    cek("Halo, jadwal kuliah besok jam 8.", 0, "AMAN")
    cek("Verifikasi akun melalui tinyurl.com", 40, "WASPADA")
    cek("Data dikunci. Bayar tebusan sekarang juga.", 80, "BERBAHAYA")


def uji_batas():
    cek("PIN", 25, "AMAN")                              # di bawah 30
    cek("Akun diblokir, segera", 30, "WASPADA")         # tepat 30
    cek("Tebusan dan informasi pribadi", 55, "WASPADA")  # di bawah 60
    cek("Tebusan dan PIN", 60, "BERBAHAYA")             # tepat 60


def uji_aneh():
    cek("", 0, "AMAN")
    cek("   \n\t ", 0, "AMAN")
    cek("12345 67890", 0, "AMAN")
    cek("kata    sandi", 25, "AMAN")                    # spasi ganda
    cek("kata\nsandi", 25, "AMAN")                      # ganti baris
    cek("opininya", 0, "AMAN")                          # bukan kata "pin"
    for salah in (None, 123, ["otp"], b"otp"):
        try:
            analisis_detail(salah)
        except TypeError:
            continue
        raise AssertionError(f"{salah!r} seharusnya ditolak")


def uji_panjang_dan_banyak_indikator():
    cek("halo " * 990 + "segera kirim OTP", 35, "WASPADA")
    hasil = analisis_detail("URGENT segera: OTP, PIN, password, tebusan, klik link")
    assert hasil["skor"] == 100 and hasil["skor_sebelum_batas"] > 100


def uji_keterbatasan():
    """Hasil di bawah ini MEMANG keliru; dicatat sebagai keterbatasan."""
    # False positive: peringatan resmi dinilai berbahaya.
    cek("Bank tidak pernah meminta password, PIN, atau OTP.", 75, "BERBAHAYA")
    # False negative: penipuan tanpa frasa yang terdaftar.
    cek("Foto kartu ATM kamu depan belakang lalu kirim ke saya ya.", 0, "AMAN")


def uji_log_dan_cli():
    with tempfile.TemporaryDirectory() as folder:
        asli = log_hasil.FILE_HASIL
        log_hasil.FILE_HASIL = os.path.join(folder, "hasil.csv")
        try:
            assert log_hasil.kode_valid("P01")
            for salah in ("p01", "P1", "Budi", "", None, "P01,x"):
                assert not log_hasil.kode_valid(salah), salah
            log_hasil.tulis_hasil("P01", "terminal", "BEBAS", "=1+1\nbaris dua",
                                  analisis_detail("otp"))
            with open(log_hasil.FILE_HASIL, encoding="utf-8") as f:
                isi = f.read()
            assert "'=1+1 baris dua" in isi and isi.count("\n") == 2
            with open(log_hasil.FILE_HASIL, "a", encoding="utf-8") as f:
                f.write("baris,rusak\n")
            assert log_hasil.ringkasan()["jumlah_analisis"] == 1
        finally:
            log_hasil.FILE_HASIL = asli
    assert main.baca_pilihan(" 2 ", 8) == 2
    for salah in ("", "0", "9", "dua", "-1"):
        try:
            main.baca_pilihan(salah, 8)
        except ValueError:
            continue
        raise AssertionError(f"pilihan {salah!r} seharusnya ditolak")
    assert len(main.baca_skenario()) == 8


def uji_tebakan():
    """Tebakan pengguna dicatat, dan hasil.csv format lama tidak kehilangan data."""
    with tempfile.TemporaryDirectory() as folder:
        asli = log_hasil.FILE_HASIL
        log_hasil.FILE_HASIL = os.path.join(folder, "hasil.csv")
        try:
            with open(log_hasil.FILE_HASIL, "w", encoding="utf-8") as f:
                f.write("kode,waktu,sumber,skenario,pesan,skor,kategori\n"
                        "P01,2026-12-01 10:00:00,web,S1,halo,0,AMAN\n")
            log_hasil._migrasi_jika_perlu()
            log_hasil.tulis_hasil("P02", "web", "S2", "otp", analisis_detail("otp"), "AMAN")
            log_hasil.tulis_hasil("P02", "web", "S2", "otp", analisis_detail("otp"), "BERBAHAYA")
            r = log_hasil.ringkasan()
            assert r["jumlah_analisis"] == 3, r
            assert (r["jumlah_tebakan"], r["tebakan_tepat"]) == (2, 1), r
            assert r["keliru_per_skenario"] == {"S2": 1}, r
        finally:
            log_hasil.FILE_HASIL = asli


def uji_web():
    try:
        import app as web
    except ImportError:
        print("DILEWATI uji_web: Flask belum terpasang")
        return
    tercatat = []
    asli = web.tulis_hasil, web.simpan_hasil
    web.tulis_hasil = lambda *a: tercatat.append(a)
    web.simpan_hasil = lambda *a: (_ for _ in ()).throw(RuntimeError("tanpa database"))
    try:
        klien = web.app.test_client()
        assert klien.get("/").status_code == 200
        assert len(klien.get("/api/skenario").get_json()) == 8
        for isi in ({}, {"pesan": "  "}, {"pesan": 5}, [1, 2], {"pesan": "a" * 5001}):
            assert klien.post("/api/analisis", json=isi).status_code == 400, isi
        assert klien.post("/api/analisis", data="bukan json").status_code == 400
        jawab = klien.post("/api/analisis", json={"pesan": "Kirim OTP dan PIN", "kode": "P01"})
        data = jawab.get_json()
        assert jawab.status_code == 200 and data["skor"] == analisis_detail("Kirim OTP dan PIN")["skor"]
        assert len(data["semua_kategori"]) == 5 and data["rekomendasi"]
        klien.post("/api/analisis", json={"pesan": "halo", "kode": "Budi"})
        assert len(tercatat) == 1                        # kode tidak sah tidak dicatat
    finally:
        web.tulis_hasil, web.simpan_hasil = asli


if __name__ == "__main__":
    for uji in (uji_normal, uji_batas, uji_aneh, uji_panjang_dan_banyak_indikator,
                uji_keterbatasan, uji_log_dan_cli, uji_tebakan, uji_web):
        uji()
        print("LULUS", uji.__name__)
