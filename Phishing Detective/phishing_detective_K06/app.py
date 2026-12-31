"""Server web Phishing Detective (Flask).

Tugas file ini hanya sebagai "jembatan":
    browser (HTML/JS)  <-->  app.py (Flask)  <-->  Skenario.py (hitung skor)

Tampilan TIDAK ada di sini. Tampilan ada di:
    templates/index.html  -> struktur halaman
    static/style.css      -> warna dan tata letak
    static/script.js      -> perilaku tombol dan komunikasi dengan server

Cara menjalankan:
    pip install -r requirements.txt
    python app.py
Lalu buka http://127.0.0.1:5000 di browser.
"""

from flask import Flask, jsonify, render_template, request

# Mesin deteksi milik kita sendiri (algoritma tidak diubah).
from Skenario import INDIKATOR, analisis_detail
# Fungsi membaca scenarios.json yang sama dengan program terminal.
from main import baca_skenario
# Log anonim yang sama dengan versi terminal (hasil.csv).
from log_hasil import PILIHAN_TEBAKAN, buat_kode_pengguna, kode_valid, tulis_hasil
# Database untuk menyimpan hasil deteksi ke PostgreSQL (opsional).
from database import kode_berikutnya, simpan_hasil

app = Flask(__name__)

BATAS_PANJANG_PESAN = 5000   # sama dengan maxlength di textarea


@app.route("/")
def halaman_utama():
    """Membuka halaman web: Flask mengirim templates/index.html."""
    return render_template("index.html")


@app.route("/api/skenario")
def daftar_skenario():
    """Mengirim isi scenarios.json ke browser (untuk pilihan skenario)."""
    return jsonify(baca_skenario())


@app.route("/api/kode", methods=["POST"])
def kode_baru():
    """Memberi kode pseudonim baru (P01, P02, ...) untuk satu pengunjung."""
    try:
        return jsonify({"kode": kode_berikutnya()})   # dari Neon: tidak kembar antar perangkat
    except Exception as error:
        app.logger.warning("Kode dari database gagal (%s)", type(error).__name__)
        return jsonify({"kode": buat_kode_pengguna()})  # cadangan: dari hasil.csv


def cari_id_skenario(pesan):
    """Kalau pesan sama persis dengan skenario di scenarios.json -> 'S<id>', selain itu 'BEBAS'."""
    for skenario in baca_skenario():
        if skenario["pesan"].strip() == pesan.strip():
            return f"S{skenario['id']}"
    return "BEBAS"


@app.route("/api/analisis", methods=["POST"])
def analisis():
    """Menerima pesan dari browser, menghitung skor, lalu mengirim hasilnya."""
    # silent=True: kalau kiriman bukan JSON yang benar, hasilnya None (tidak crash).
    data = request.get_json(silent=True)
    if not isinstance(data, dict):   # misalnya kiriman berupa list atau angka
        data = {}
    pesan = data.get("pesan")

    # Pemeriksaan input: harus teks, tidak kosong, dan tidak terlalu panjang.
    if not isinstance(pesan, str) or not pesan.strip():
        return jsonify({"error": "Pesan masih kosong. Tempel pesan terlebih dahulu."}), 400
    if len(pesan) > BATAS_PANJANG_PESAN:
        return jsonify({"error": f"Pesan terlalu panjang (maksimal {BATAS_PANJANG_PESAN} karakter)."}), 400

    # Inilah inti proyek: Skenario.py menghitung skor dan status.
    hasil = analisis_detail(pesan)
    # Simpan ke database PostgreSQL (opsional). Kalau gagal, analisis tetap jalan.
    try:
        kode = data.get("kode")
        tebakan = data.get("tebakan")
        simpan_hasil(hasil,
                     kode if kode_valid(kode) else None,
                     cari_id_skenario(pesan),
                     tebakan if tebakan in PILIHAN_TEBAKAN else None)
        app.logger.info("Tersimpan ke database")
    except RuntimeError as error:
        # Pesan buatan sendiri dari database.py, aman ditampilkan.
        app.logger.warning("Database dilewati: %s", error)
    except Exception as error:
        # Hanya jenis error yang dicatat, supaya kredensial tidak ikut tercetak.
        app.logger.warning("Gagal menyimpan ke database (%s, kode %s)",
                           type(error).__name__, getattr(error, "pgcode", None))

    # Daftar semua kategori ikut dikirim supaya tampilan bisa menandai
    # kategori yang "ditemukan" dan "tidak ditemukan".
    hasil["semua_kategori"] = list(INDIKATOR.keys())

    # Catat hasil secara anonim (identitas asli TIDAK disimpan, pesan simulasi ikut dicatat). Kode hanya dicatat
    # kalau bentuknya valid, supaya isian aneh tidak masuk ke hasil.csv.
    kode = data.get("kode")
    if kode_valid(kode):
        tebakan = data.get("tebakan")
        if tebakan not in PILIHAN_TEBAKAN:
            tebakan = ""
        try:
            tulis_hasil(kode, "web", cari_id_skenario(pesan), pesan, hasil, tebakan)
        except OSError as error:   # contoh: hasil.csv sedang dibuka di Excel
            app.logger.warning("hasil.csv tidak bisa ditulis (%s)", type(error).__name__)
    return jsonify(hasil)


if __name__ == "__main__":
    # host 127.0.0.1 = hanya bisa dibuka dari komputer sendiri (lebih aman).
    app.run(host="127.0.0.1", port=5000, debug=True)
