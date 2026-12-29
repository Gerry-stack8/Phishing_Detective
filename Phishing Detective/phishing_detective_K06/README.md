# Phishing Detective (Mini PBL - Kelompok 6)

Aplikasi pembelajaran keamanan siber untuk mengenali indikator phishing dan
ransomware pada pesan teks. Metode: **rule-based** (pencocokan kata/frasa
sederhana), bukan AI atau machine learning.

**Gunakan HANYA pesan simulasi.** Jangan masukkan password, OTP, PIN, atau data pribadi asli.

## Tujuan dan fitur

Banyak penipuan lewat pesan memancing korban agar terburu-buru. Aplikasi ini
melatih pengguna mengenali tandanya sebelum bertindak.
Fitur: skor 0-100, status, alasan per frasa, rekomendasi, skenario dummy,
kode pseudonim, log anonim, versi web dan terminal.

## Instalasi dan cara menjalankan (Linux)

    python3 -m venv .venv
    . .venv/bin/activate
    pip install -r requirements.txt

Versi terminal (tidak butuh library tambahan):

    python3 main.py          # Windows: python main.py

Versi web:

    python3 app.py
    # lalu buka http://127.0.0.1:5000 di browser

Database Neon (opsional): buat file `.env` di folder ini berisi satu baris
`DATABASE_URL=...` dari dashboard Neon. File ini **jangan pernah diunggah**.
Tabel yang dipakai: `scan_history`.
Tanpa database, analisis dan hasil.csv tetap berjalan.

Hosting (misalnya Render): build `pip install -r requirements.txt`,
start `gunicorn app:app`, dan isi `DATABASE_URL` di menu Environment.

Menjalankan tes otomatis:

    python3 test_phishing.py   # uji assert: normal, batas, aneh, log, web
    python3 Skenario.py        # contoh bawaan, lalu demo (ketik: keluar)

## Contoh sesi (keluaran asli main.py, dipotong)

    Pilih nomor skenario: 2
    Skor risiko : 100/100
    Status      : BERBAHAYA
      - otp (+25) [Permintaan informasi sensitif]
      - bit.ly (+25) [Tautan dan tindakan mencurigakan]

## Dokumentasi algoritma

`docs/flowchart.md` dan `docs/pseudocode.txt`.

## Anggota dan peran

- Ricky Bintan Raditya: (lengkapi NIM) layout visual dan backend
- Muhammad Al Gerry (4332611051): UI, database, backend
- Anggota lain: (lengkapi nama, NIM, peran)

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
    chmod 640 hasil.csv      # pemilik baca/tulis, grup hanya baca
    ls -l hasil.csv
    sha256sum hasil.csv > hasil.sha256
    sha256sum -c hasil.sha256
    python3 log_hasil.py     # ringkasan: jumlah pengguna, sebaran status

## Batasan

- Pencocokan frasa sederhana, tidak memahami konteks kalimat.
- Hasil AMAN bukan jaminan pesan benar-benar aman.
- False positive: "Bank tidak pernah meminta password, PIN, atau OTP" bernilai 75.
- False negative: penipuan tanpa frasa terdaftar bernilai 0.
- Frasa yang tumpang tindih ("segera" dan "segera ambil") dihitung keduanya.
