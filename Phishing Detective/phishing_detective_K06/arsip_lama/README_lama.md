# Phishing Detective (Mini PBL - Kelompok 6)
CLI Python edukatif untuk mendeteksi indikator phishing & ransomware (studi kasus BSI 2023).
Gunakan HANYA pesan simulasi. Jangan masukkan password/OTP/PIN/data asli.

## Jalankan (Linux)
    cd phishing_detective
    python3 main.py
    cat logs/analysis.log      # bukti audit log

## Struktur
    main.py        # menu CLI, input, output, penulisan log
    scenarios.py   # kamus kata kunci + scoring + level
    logs/          # dibuat otomatis, berisi analysis.log

## Aturan skor
Skor = jumlah poin kategori yang terdeteksi (maks 100).
Poin kategori = bobot + 5 tiap kata tambahan (maks 2x bobot).
Bobot: kredensial 30, ransomware 30, tautan 20, urgensi 15, ancaman_akun 15, hadiah 10.
Bonus +10 jika tautan + kredensial. Jika >=2 kata ransomware, skor minimal 60.
Level: 0-29 AMAN | 30-59 WASPADA | 60-100 BERBAHAYA.
