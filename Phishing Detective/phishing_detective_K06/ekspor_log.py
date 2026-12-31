"""Ekspor log dari database Neon ke log_neon.csv. Jalankan: python ekspor_log.py"""
import csv
import os

from database import get_connection

TUJUAN = os.path.join(os.path.dirname(os.path.abspath(__file__)), "log_neon.csv")


def ekspor():
    conn = get_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute("SELECT * FROM scan_history ORDER BY id")
            judul = [kolom[0] for kolom in cursor.description]
            baris = cursor.fetchall()
    finally:
        conn.close()

    with open(TUJUAN, "w", encoding="utf-8", newline="") as file:
        penulis = csv.writer(file, lineterminator="\n")
        penulis.writerow(judul)
        penulis.writerows(baris)

    ditebak = [dict(zip(judul, b)) for b in baris if dict(zip(judul, b)).get("tepat") is not None]
    print(f"{len(baris)} baris diekspor ke log_neon.csv")
    print(f"Tebakan tepat: {sum(b['tepat'] for b in ditebak)} dari {len(ditebak)}")


if __name__ == "__main__":
    try:
        ekspor()
    except Exception as error:   # hanya jenis error, supaya kredensial tidak tercetak
        print(f"Ekspor gagal ({type(error).__name__})")
