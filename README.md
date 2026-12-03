![Phishing Detective](assets/banner.png)

<div align="center">

# PHISHING DETECTIVE

### Mengenali Pesan Mencurigakan

**Detect. Analyze. Protect.**

A rule-based phishing detection system designed to identify suspicious messages through keyword indicators, risk scoring, and security recommendations.

</div>

---

## About The Project

**Phishing Detective** merupakan proyek pengembangan sistem pendeteksi pesan mencurigakan yang menggunakan pendekatan *Rule-Based Detection*.

Sistem menganalisis teks berdasarkan indikator tertentu, menghitung tingkat risiko, kemudian memberikan hasil analisis dan rekomendasi keamanan kepada pengguna.

Proyek ini dikembangkan sebagai bagian dari pembelajaran dan penerapan konsep Cyber Security.

## Features

- **Keyword Detection** – Mendeteksi kata dan frasa yang berkaitan dengan phishing.
- **Risk Scoring** – Menghitung tingkat risiko berdasarkan bobot indikator.
- **Threat Classification** – Mengelompokkan hasil menjadi beberapa tingkat risiko.
- **Security Recommendations** – Memberikan rekomendasi berdasarkan indikator yang ditemukan.

## Detection Categories

| Category | Description |
|---|---|
| Sensitive Information | Permintaan informasi sensitif |
| Urgency & Pressure | Urgensi dan tekanan |
| Suspicious Links | Tautan dan tindakan mencurigakan |
| Ransomware Indicators | Indikator ancaman ransomware |

## How It Works

```text
       USER INPUT
            |
            v
     TEXT PROCESSING
            |
            v
    KEYWORD DETECTION
            |
            v
      RISK SCORING
            |
            v
   RISK CLASSIFICATION
            |
            v
    RECOMMENDATIONS
            |
            v
       FINAL RESULT
```

## Risk Classification

| Risk Level | Description |
|---|---|
| 🟢 AMAN | Tidak ditemukan indikator risiko yang terdeteksi |
| 🟡 WASPADA | Terdapat indikator yang perlu diperhatikan |
| 🔴 BERBAHAYA | Ditemukan indikator dengan tingkat risiko tinggi |

## Technologies Used

- Python
- HTML
- CSS
- JavaScript

## Project Structure

```text
Phishing-Detective/
│
├── assets/
│   └── banner.png
│
├── main.py
├── scenarios.py
├── README.md
│
└── requirements.txt
```

*Struktur ini dapat disesuaikan dengan struktur folder proyek yang sebenarnya.*

## Installation

1. Clone repository:

```bash
git clone https://github.com/USERNAME/Phishing-Detective.git
```

2. Masuk ke folder proyek:

```bash
cd Phishing-Detective
```

3. Jalankan program:

```bash
python main.py
```

## Disclaimer

Phishing Detective menggunakan pendekatan berbasis aturan dan pencocokan kata. Hasil analisis merupakan indikator awal, bukan jaminan bahwa suatu pesan pasti aman atau berbahaya.

## Contributors

Developed by **Phishing Detective Team**

---

<div align="center">

**PHISHING DETECTIVE**

*Recognize Suspicious Messages. Stay Protected.*

</div>
