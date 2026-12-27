# Phishing Detective (Mini PBL - Kelompok 6)

Aplikasi pembelajaran keamanan siber untuk mengenali indikator phishing dan
ransomware pada pesan teks. Metode: **rule-based** (pencocokan kata/frasa
sederhana), bukan AI atau machine learning.

**Gunakan HANYA pesan simulasi.** Jangan masukkan password, OTP, PIN, atau data pribadi asli.

## Cara menjalankan

Versi terminal (Linux/Windows):

    python3 main.py          # Windows: python main.py

Versi web (sekali saja: `pip install -r requirements.txt`):

    python3 app.py
    # lalu buka http://127.0.0.1:5000 di browser

Database Neon (opsional): buat file `.env` di folder ini berisi satu baris
`DATABASE_URL=...` dari dashboard Neon. File ini **jangan pernah diunggah**.
Tabel yang dipakai: `scan_history`.
Tanpa database, analisis dan hasil.csv tetap berjalan.

Hosting (misalnya Render): build `pip install -r requirements.txt`,
start `gunicorn app:app`, dan isi `DATABASE_URL` di menu Environment.

Menjalankan tes otomatis:

    python3 Skenario.py

## Struktur folder

    app.py            server Flask: jembatan antara web dan Skenario.py
    log_hasil.py      log anonim: kode P01.., tulis hasil.csv, ringkasan (dipakai terminal & web)
    main.py           menu terminal: pilih skenario, analisis, riwayat, tulis hasil.csv
    Skenario.py       mesin deteksi: frasa, bobot, skor, status, rekomendasi, tes
    scenarios.json    8 skenario pesan dummy
    database.py       simpan skor, status, indikator ke Neon PostgreSQL
    requirements.txt  daftar library
    templates/        index.html  (struktur halaman web)
    static/           style.css, script.js, logo, images/, videos/
    static/Phishing-Knowledge/   portal materi edukasi
    hasil.csv         dibuat otomatis oleh main.py (anonim)

## Alur program

scenario (pesan dummy) -> decision (pengguna memilih/mengetik pesan)
-> security indicator (frasa mencurigakan) -> algorithm (jumlah bobot = skor)
-> feedback (skor, status, alasan, rekomendasi).

## Aturan skor (sesuai Skenario.py)

- Ada 5 kategori indikator: Urgensi dan tekanan, Permintaan informasi sensitif,
  Hadiah dan iming-iming, Tautan dan tindakan mencurigakan, Indikator ancaman ransomware.
- Setiap frasa yang ditemukan menambah bobotnya ke skor. Frasa yang sama dihitung satu kali.
- Skor maksimal 100.
- Status: 0-29 AMAN | 30-59 WASPADA | 60-100 BERBAHAYA.

## Penyimpanan hasil (anonim)

`hasil.csv` berisi kolom `kode,waktu,sumber,skenario,pesan,skor,kategori` (sumber = terminal atau web). Kode pengguna berupa
pseudonim (P01, P02, ...). Identitas asli tidak disimpan; **isi pesan simulasi ikut dicatat**, jadi pengguna wajib memakai pesan simulasi saja.

Contoh perintah Linux untuk memeriksa hasil:

    cat hasil.csv
    grep BERBAHAYA hasil.csv
    chmod 600 hasil.csv
    python3 log_hasil.py     # ringkasan: jumlah pengguna, sebaran status

## Batasan

- Pencocokan frasa sederhana, tidak memahami konteks kalimat.
- Hasil AMAN bukan jaminan pesan benar-benar aman.
