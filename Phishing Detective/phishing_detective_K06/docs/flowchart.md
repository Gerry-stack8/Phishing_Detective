# Flowchart Phishing Detective

## Menu terminal (nomor = komentar di main.py)

```mermaid
flowchart TD
    M([Mulai]) --> K["(1) Buat kode pengguna"]
    K --> T["(2) Tampilkan menu"]
    T --> I["(3) Input pilihan"]
    I --> A{"(4) pilih 1?"}
    A -- ya --> S[Pilih skenario dan analisis] --> T
    A -- tidak --> B{"(5) pilih 2?"}
    B -- ya --> P[Ketik pesan dan analisis] --> T
    B -- tidak --> C{"(6) pilih 3?"}
    C -- ya --> R[Tampilkan riwayat] --> T
    C -- tidak --> D{"(7) pilih 0?"}
    D -- ya --> X([Selesai])
    D -- tidak --> E["(8) Pilihan tidak valid"] --> T
```

## Perhitungan skor (analisis_detail di Skenario.py)

```mermaid
flowchart TD
    A([Mulai]) --> B{Pesan berupa teks?}
    B -- tidak --> C[TypeError] --> Z([Selesai])
    B -- ya --> Q[Pengguna menebak: Aman, Waspada, atau Berbahaya]
    Q --> D[Huruf kecil dan rapikan spasi]
    D --> E[Cocokkan setiap frasa, jumlahkan bobot]
    E --> F[skor = min jumlah, 100]
    F --> G{skor >= 60?}
    G -- ya --> H[BERBAHAYA]
    G -- tidak --> I{skor >= 30?}
    I -- ya --> J[WASPADA]
    I -- tidak --> K[AMAN]
    H --> L[Tampilkan alasan dan rekomendasi]
    J --> L
    K --> L
    L --> Z
```
