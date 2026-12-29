import os
import json
from pathlib import Path
from urllib.parse import urlparse

try:
    from dotenv import load_dotenv
except ImportError:      # tanpa python-dotenv, pakai environment variable saja
    load_dotenv = None

# .env dibaca dari folder yang sama dengan file ini,
# dari folder mana pun Flask dijalankan.
# utf-8-sig: tetap terbaca kalau Notepad menambahkan tanda BOM di awal file.
if load_dotenv:
    load_dotenv(Path(__file__).resolve().parent / ".env", encoding="utf-8-sig")

def get_connection():
    url = os.getenv("DATABASE_URL", "").strip()

    # Tanpa pemeriksaan ini, psycopg2 akan mencoba localhost:5432.
    # Pesan error sengaja tidak memuat isi URL (ada password di dalamnya).
    if not url:
        raise RuntimeError(
            "DATABASE_URL belum tersedia. Isi di file .env (satu folder dengan "
            "database.py) atau di Environment Variable."
        )
    if not url.startswith(("postgresql://", "postgres://")) or "@" not in url \
            or not urlparse(url).hostname:
        raise RuntimeError(
            "Format DATABASE_URL salah. Harus diawali postgresql:// dan memuat "
            "alamat host dari Neon."
        )

    # Diimpor di sini supaya web tetap bisa jalan walau psycopg2 belum terpasang.
    import psycopg2
    return psycopg2.connect(url, connect_timeout=10)

# === FUNGSI PENYIMPANAN NEON ===
def simpan_hasil(hasil):
    conn = get_connection()

    try:
        with conn:
            with conn.cursor() as cursor:
                cursor.execute(
                    """
                    INSERT INTO scan_history
                    (risk_score, classification, indicators)
                    VALUES (%s, %s, %s::jsonb)
                    """,
                    (
                        hasil["skor"],
                        hasil["status"],
                        json.dumps(hasil["indikator"])
                    )
                )
    finally:
        conn.close()
