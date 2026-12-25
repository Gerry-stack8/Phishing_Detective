# Modul DKS Analyst: aturan analisis berbasis kata kunci (keyword scoring)
import json
import re

# kata kunci: (bobot skor, kategori)
SUSPICIOUS_KEYWORDS = {
    # Urgensi / kepanikan palsu
    "terblokir": (35, "urgensi"), "urgent": (25, "urgensi"), "segera": (20, "urgensi"),
    "darurat": (25, "urgensi"), "pemberitahuan penting": (15, "urgensi"),
    # Tautan / akses eksternal berbahaya
    "klik": (30, "tautan"), "bit.ly": (40, "tautan"), "tinyurl": (40, "tautan"),
    "link": (25, "tautan"), "tautan": (25, "tautan"), "download": (30, "tautan"), "unduh": (30, "tautan"),
    # Hadiah / iming-iming
    "pemenang": (40, "hadiah"), "hadiah": (35, "hadiah"), "bonus": (25, "hadiah"), "undian": (30, "hadiah"),
    # Kredensial / data sensitif
    "otp": (30, "kredensial"), "pin": (30, "kredensial"), "password": (35, "kredensial"),
    "kata sandi": (35, "kredensial"), "rekening": (25, "kredensial"),
    # Ransomware / ancaman siber (kasus BSI)
    "terenkripsi": (45, "ransomware"), "dikunci": (45, "ransomware"), "ransom": (50, "ransomware"),
    "pemulihan": (35, "ransomware"), "database": (30, "ransomware"), "server": (30, "ransomware"),
    "admin": (20, "ransomware"),
}

# Rekomendasi tindakan per kategori
RECOMMENDATIONS = {
    "urgensi": "Jangan panik. Pesan yang menekan agar bertindak cepat adalah ciri social engineering.",
    "tautan": "Jangan klik tautan atau unduh file dari pesan tak dikenal. Buka situs resmi lewat browser sendiri.",
    "hadiah": "Abaikan pesan hadiah/undian yang tidak pernah Anda ikuti.",
    "kredensial": "Jangan pernah membagikan PIN, OTP, atau password kepada siapa pun, termasuk yang mengaku petugas bank.",
    "ransomware": "Laporkan ke tim IT/keamanan, putuskan perangkat dari jaringan, dan jangan membayar tebusan. Pastikan ada backup.",
}
RECOMMEND_SAFE = "Pesan tampak aman. Tetap waspada dan verifikasi pengirim bila ragu."


def _match(word, text):
    # kata utuh (boleh akhiran an/nya/lah), agar "pin" tidak cocok dengan "shipping"
    return re.search(r"(?<!\w)" + re.escape(word) + r"(?:nya|an|lah)?(?!\w)", text) is not None


def analyze_custom_message(message):
    score = 10
    reasons, categories = [], []
    msg_lower = message.lower()
    for word, (weight, cat) in SUSPICIOUS_KEYWORDS.items():
        if _match(word, msg_lower):
            score += weight
            reasons.append(word)
            if cat not in categories:
                categories.append(cat)
    score = min(score, 100)

    if score <= 20:
        risk_level = "AMAN (Low Risk)"
        analysis = "Tidak ditemukan kata kunci ancaman yang mencurigakan."
    elif score <= 60:
        risk_level = "WASPADA (Medium Risk)"
        analysis = f"Terdeteksi indikasi mencurigakan dari kata: {', '.join(reasons)}."
    else:
        risk_level = "BERBAHAYA (High Risk Phishing / Ransomware)"
        analysis = f"Bahaya! Mengandung unsur manipulasi psikologis / social engineering dari kata: {', '.join(reasons)}."

    recommendations = [RECOMMENDATIONS[c] for c in categories] or [RECOMMEND_SAFE]
    return {"message": message, "score": score, "risk_level": risk_level,
            "analysis": analysis, "recommendations": recommendations}


def load_scenarios(path="scenarios.json"):
    """Membaca skenario pesan simulasi (dummy) dari berkas JSON."""
    with open(path, encoding="utf-8") as f:
        return json.load(f)
