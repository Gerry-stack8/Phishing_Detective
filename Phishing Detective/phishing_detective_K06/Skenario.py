"""
Phishing Detective: contoh sederhana untuk belajar Python.

File ini memeriksa pesan dengan mencari kata atau frasa tertentu.
Hasilnya hanya perkiraan, bukan kepastian bahwa pesan aman atau berbahaya.

Fungsi analisis_pesan() dan analisis_detail() tetap tersedia agar file ini
masih bisa digunakan oleh program lain, misalnya main.py.
"""

import re


# Setiap kategori berisi daftar frasa dan nilai skornya.
# Skor yang lebih besar berarti frasa tersebut dianggap lebih mencurigakan.
# === Daftar kategori dan nilai skor ===
# === (segera          ,      10)    ===
INDIKATOR = {
    # ========================================================
    # [01] Urgensi dan Tekanan |
    # ========================================================
    "Urgensi dan tekanan": [
        ("akun akan diblokir", 20),
        ("akun akan dihapus", 20),
        ("akun dibekukan", 20),
        ("barang ilegal", 20),
        ("barangnya ilegal", 20),
        ("bea cukai", 15),
        ("akun diblokir", 20),
        ("batas waktu", 10),
        ("dalam 1 jam", 15),
        ("dalam 24 jam", 15),
        ("dalam waktu dekat", 10),
        ("jika tidak segera", 15),
        ("kesempatan terakhir", 15),
        ("layanan dihentikan", 20),
        ("paling lambat hari ini", 15),
        ("pemeriksaan besar-besaran", 20),
        ("pihak kepolisian", 15),
        ("rekening anda diblokir", 20),
        ("rekening diblokir", 20),
        ("segera", 10),
        ("segera lakukan verifikasi", 15),
        ("segera ambil", 15),
        ("sekarang juga", 15),
        ("sebelum terlambat", 15),
        ("tindakan segera diperlukan", 15),
        ("terakhir kali", 10),
        ("terblokir", 20),
        ("urgent", 10),
        ("verifikasi sekarang", 15),
    ],

    # ========================================================
    # [02] Permintaan Informasi Sensitif |
    # ========================================================
    "Permintaan informasi sensitif": [
        ("akses akun", 15),
        ("cvv", 25),
        ("data kartu", 25),
        ("data login", 20),
        ("informasi pribadi", 20),
        ("informasi sensitif", 20),
        ("kata sandi", 25),
        ("kode keamanan", 20),
        ("kode verifikasi", 20),
        ("nama ibu kandung", 20),
        ("nomor kartu kredit", 25),
        ("nomor kartu debit", 25),
        ("nomor ktp", 20),
        ("nomor rekening", 15),
        ("otp", 25),
        ("password", 25),
        ("pin", 25),
        ("tanggal kedaluwarsa kartu", 20),
        ("username", 15),
    ],

    # ========================================================
    # [03] Hadiah dan iming-iming |
    # ========================================================
    "Hadiah dan iming-iming": [
        ("anda mendapatkan", 15),
        ("anda pemenang", 20),
        ("hadiah gratis", 15),
        ("klaim bonus", 15),
        ("klaim hadiah", 20),
        ("kouta", 15),
        ("kuota gratis", 15),
        ("pemenang undian", 20),
        ("undian berhadiah", 15),
    ],

    # ========================================================
    # [04] Tautan dan tindakan mencurigakan |
    # ========================================================
    "Tautan dan tindakan mencurigakan": [
        ("bit.ly", 25),
        ("buka tautan berikut", 15),
        ("cutt.ly", 25),
        ("download aplikasi", 20),
        ("isi formulir", 15),
        ("is.gd", 25),
        ("klik link", 15),
        ("klik tautan", 15),
        ("link di bawah ini", 20),
        ("link dibawah ini", 20),
        ("konfirmasi identitas", 15),
        ("masuk melalui tautan", 20),
        ("perbarui data", 15),
        ("perbarui informasi akun", 20),
        ("s.id", 25),
        ("tautan berikut", 15),
        ("tautan tidak dikenal", 20),
        ("tautan verifikasi", 20),
        ("tinyurl.com", 25),
        ("t.co", 25),
        ("unduh aplikasi", 20),
        ("unggah dokumen", 15),
        ("verifikasi akun", 15),
    ],

    # ========================================================
    # [05] Ancaman Ransomware | 
    # ========================================================
    "Indikator ancaman ransomware": [
        ("akses data dibatasi", 25),
        ("bayar untuk membuka", 35),
        ("data akan dihapus", 30),
        ("data akan dipublikasikan", 30),
        ("data dikunci", 30),
        ("data tidak dapat diakses", 25),
        ("file dikunci", 30),
        ("file terenkripsi", 30),
        ("file tidak dapat dibuka", 25),
        ("kunci dekripsi", 30),
        ("membayar tebusan", 35),
        ("ransom", 30),
        ("tebusan", 35),
        ("tebusan harus dibayar", 35),
        ("terenkripsi", 30),
        ("waktu pembayaran", 15),
    ],
}


# Saran yang ditampilkan sesuai dengan status hasil pemeriksaan.
REKOMENDASI = {
    "AMAN": (
        "Tidak ditemukan indikator dalam daftar. Tetap periksa identitas "
        "pengirim dan konteks pesan."
    ),
    "WASPADA": (
        "Jangan buru-buru mengikuti instruksi. Verifikasi melalui kanal "
        "resmi yang Anda buka sendiri."
    ),
    "BERBAHAYA": (
        "Jangan klik tautan atau membagikan OTP, PIN, dan kata sandi. "
        "Laporkan pesan mencurigakan ke pihak terkait."
    ),
}


def frasa_ditemukan(teks, frasa):
    """Periksa apakah frasa muncul sebagai kata/frasa utuh di dalam teks."""
    # Batas ini mencegah "pin" ikut terdeteksi di dalam kata "opininya".
    pola = r"(?<!\w)" + re.escape(frasa) + r"(?!\w)"
    return re.search(pola, teks) is not None


def analisis_pesan(pesan):
    """Kembalikan skor, status, dan daftar indikator yang ditemukan."""
    hasil = analisis_detail(pesan)
    return hasil["skor"], hasil["status"], hasil["indikator"]


def analisis_detail(pesan):
    """Periksa pesan dan kembalikan hasil lengkap dalam bentuk dictionary."""
    if not isinstance(pesan, str):
        raise TypeError("Pesan harus berupa teks (str).")

    # Ubah ke huruf kecil agar "OTP" dan "otp" dianggap sama.
    teks = pesan.casefold()
    skor_sebelum_batas = 0
    indikator_ditemukan = []
    alasan = []

    # Periksa satu per satu kategori, lalu frasa di dalam kategori itu.
    for kategori, daftar_frasa in INDIKATOR.items():
        for frasa, bobot in daftar_frasa:
            if frasa_ditemukan(teks, frasa):
                skor_sebelum_batas += bobot
                indikator_ditemukan.append(frasa)
                alasan.append(
                    {
                        "kategori": kategori,
                        "kata_kunci": frasa,
                        "bobot": bobot,
                    }
                )

    # Skor yang ditampilkan tidak pernah lebih dari 100.
    skor = min(skor_sebelum_batas, 100)

    # Tentukan status berdasarkan skor.
    if skor >= 60:
        status = "BERBAHAYA"
    elif skor >= 30:
        status = "WASPADA"
    else:
        status = "AMAN"

    # Semua informasi ini dipakai oleh tampilan program utama.
    return {
        "skor": skor,
        "skor_sebelum_batas": skor_sebelum_batas,
        "status": status,
        "indikator": indikator_ditemukan,
        "alasan": alasan,
        "rekomendasi": REKOMENDASI[status],
    }


def uji_otomatis():
    """Jalankan contoh pemeriksaan untuk memastikan hasilnya sesuai."""
    contoh_pesan = [
        ("Selamat pagi, jadwal rapat pukul 10.", 0, "AMAN"),
        ("Segera periksa informasi ini.", 10, "AMAN"),
        ("Klik tautan untuk informasi.", 15, "AMAN"),
        (
            "Rekening Anda diblokir! Segera verifikasi OTP melalui bit.ly/akun.",
            80,
            "BERBAHAYA",
        ),
        ("Data dikunci. Bayar tebusan sekarang juga.", 80, "BERBAHAYA"),
        ("PIN", 25, "AMAN"),
        ("Password dan kode verifikasi", 45, "WASPADA"),
        ("Pesan tentang opininya", 0, "AMAN"),
        ("Akun diblokir", 20, "AMAN"),
        ("Verifikasi akun melalui tinyurl.com", 40, "WASPADA"),
        # --- batas ambang: tepat 30 dan tepat 60 ---
        ("Akun diblokir, segera", 30, "WASPADA"),
        ("Tebusan dan informasi pribadi", 55, "WASPADA"),
        ("Tebusan dan PIN", 60, "BERBAHAYA"),
        # --- kosong, hanya spasi, dan frasa yang diulang ---
        ("", 0, "AMAN"),
        ("     ", 0, "AMAN"),
        ("OTP OTP OTP", 25, "AMAN"),
        # --- kategori hadiah ---
        # --- penipuan nyata dari user testing (sebelumnya lolos sebagai AMAN) ---
        ("Barangnya ilegal, ada pemeriksaan besar-besaran dari pihak kepolisian dan bea cukai.", 70, "BERBAHAYA"),
        ("Selamat, anda mendapatkan KOUTA sebesar 15GB, segera ambil KOUTA 15 GB pada link dibawah ini", 75, "BERBAHAYA"),
        ("Selamat! Anda pemenang undian hadiah 50 juta. Klik link berikut untuk klaim bonus.", 70, "BERBAHAYA"),
    ]

    for nomor, (pesan, skor_yang_diharapkan, status_yang_diharapkan) in enumerate(
        contoh_pesan, start=1
    ):
        hasil = analisis_detail(pesan)
        hasil_diharapkan = (skor_yang_diharapkan, status_yang_diharapkan)
        hasil_aktual = (hasil["skor"], hasil["status"])

        if hasil_aktual != hasil_diharapkan:
            raise AssertionError(
                f"Contoh {nomor} gagal. "
                f"Diharapkan {hasil_diharapkan}, tetapi mendapat {hasil_aktual}."
            )

    # Input yang bukan teks harus ditolak dengan TypeError.
    for input_salah in (123, None, ["otp"]):
        try:
            analisis_detail(input_salah)
        except TypeError:
            continue
        raise AssertionError(f"Input {input_salah!r} seharusnya ditolak.")

    print(f"LULUS: {len(contoh_pesan)} contoh pemeriksaan + 3 input tidak valid.")


if __name__ == "__main__":
    # Jalankan contoh pemeriksaan terlebih dahulu.
    uji_otomatis()

    print("\n=== DEMO PHISHING DETECTIVE ===")
    print("Gunakan pesan simulasi, bukan data atau kredensial asli.")

    while True:
        pesan = input("\nMasukkan pesan (ketik 'keluar' untuk selesai): ").strip()

        if pesan.casefold() == "keluar":
            break

        if not pesan:
            print("Pesan tidak boleh kosong.")
            continue

        hasil = analisis_detail(pesan)
        print(f"Skor: {hasil['skor']}/100 | Status: {hasil['status']}")

        if hasil["alasan"]:
            print("Alasan:")
            for item in hasil["alasan"]:
                print(
                    f"- {item['kata_kunci']} (+{item['bobot']}) "
                    f"[{item['kategori']}]"
                )
        else:
            print("Tidak ada kata kunci yang terdeteksi.")

        print("Rekomendasi:", hasil["rekomendasi"])
