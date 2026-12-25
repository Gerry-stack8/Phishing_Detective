# Tampilan web Phishing Detective (tanpa library tambahan, hanya Python bawaan)
import json
from http.server import BaseHTTPRequestHandler, HTTPServer
from scenarios import analyze_custom_message, load_scenarios
from main import log_system_activity

PORT = 8000

PAGE = """<!doctype html>
<html lang="id"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Phishing Detective</title>
<style>
body{font-family:system-ui,sans-serif;background:#f3f5f9;margin:0;color:#1d2433}
.wrap{max-width:720px;margin:0 auto;padding:24px 16px}
h1{margin:0 0 4px}.sub{color:#5b6475;margin:0 0 20px}
.card{background:#fff;border-radius:12px;padding:20px;box-shadow:0 1px 4px rgba(0,0,0,.08);margin-bottom:16px}
label{font-weight:600;display:block;margin-bottom:6px}
select,textarea{width:100%;box-sizing:border-box;padding:10px;border:1px solid #c9d0de;border-radius:8px;font:inherit;margin-bottom:14px}
textarea{min-height:110px;resize:vertical}
button{background:#1f4fd8;color:#fff;border:0;border-radius:8px;padding:11px 20px;font:inherit;font-weight:600;cursor:pointer}
button:hover{background:#173eb0}
.bar{height:14px;border-radius:7px;background:#e4e8f0;overflow:hidden;margin:8px 0}
.fill{height:100%;width:0;transition:width .4s}
.badge{display:inline-block;padding:4px 12px;border-radius:999px;color:#fff;font-weight:600}
.safe{background:#1a8a4a}.warn{background:#c77c00}.bad{background:#c62828}
li{margin-bottom:6px}.hide{display:none}.small{color:#5b6475;font-size:.9rem}
</style></head><body><div class="wrap">
<h1>Phishing Detective</h1>
<p class="sub">Uji pesan simulasi untuk mengenali indikator phishing dan ransomware. Jangan masukkan data asli (PIN, OTP, password).</p>
<div class="card">
<label for="skenario">Pilih skenario dari berkas</label>
<select id="skenario"><option value="">-- Ketik pesan sendiri --</option></select>
<label for="pesan">Teks pesan</label>
<textarea id="pesan" placeholder="Tempel atau ketik pesan simulasi di sini"></textarea>
<button onclick="analisis()">Analisis</button>
</div>
<div id="hasil" class="card hide">
<span id="level" class="badge"></span>
<h2 id="skor" style="margin:12px 0 0"></h2>
<div class="bar"><div id="fill" class="fill"></div></div>
<p id="analisis"></p>
<strong>Rekomendasi tindakan</strong><ul id="rekom"></ul>
<p class="small">Hasil tercatat otomatis ke logs/analysis.log</p>
</div></div>
<script>
let daftar=[];
fetch('/scenarios').then(r=>r.json()).then(d=>{daftar=d;const s=document.getElementById('skenario');
d.forEach(x=>{const o=document.createElement('option');o.value=x.id;o.textContent=x.id+'. '+x.judul;s.appendChild(o)})});
document.getElementById('skenario').onchange=e=>{const x=daftar.find(i=>i.id==e.target.value);document.getElementById('pesan').value=x?x.pesan:''};
function analisis(){
 const pesan=document.getElementById('pesan').value.trim();
 if(!pesan){alert('Teks tidak boleh kosong');return}
 fetch('/analyze',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({pesan})})
 .then(r=>r.json()).then(r=>{
  document.getElementById('hasil').classList.remove('hide');
  const cls=r.score<=20?'safe':(r.score<=60?'warn':'bad');
  const lv=document.getElementById('level');lv.textContent=r.risk_level;lv.className='badge '+cls;
  document.getElementById('skor').textContent='Skor risiko: '+r.score+'/100';
  const f=document.getElementById('fill');f.style.width=r.score+'%';f.className='fill '+cls;
  document.getElementById('analisis').textContent=r.analysis;
  const ul=document.getElementById('rekom');ul.innerHTML='';
  r.recommendations.forEach(t=>{const li=document.createElement('li');li.textContent=t;ul.appendChild(li)});
 });
}
</script></body></html>"""


class Handler(BaseHTTPRequestHandler):
    def _send(self, code, body, ctype):
        data = body.encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", ctype + "; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        if self.path == "/":
            self._send(200, PAGE, "text/html")
        elif self.path == "/scenarios":
            self._send(200, json.dumps(load_scenarios()), "application/json")
        else:
            self._send(404, "Tidak ditemukan", "text/plain")

    def do_POST(self):
        if self.path != "/analyze":
            return self._send(404, "Tidak ditemukan", "text/plain")
        panjang = int(self.headers.get("Content-Length", 0))
        pesan = json.loads(self.rfile.read(panjang).decode("utf-8")).get("pesan", "").strip()
        if not pesan:
            return self._send(400, json.dumps({"error": "Teks kosong"}), "application/json")
        hasil = analyze_custom_message(pesan)
        log_system_activity(hasil)
        self._send(200, json.dumps(hasil), "application/json")


if __name__ == "__main__":
    print(f"Phishing Detective web berjalan di port {PORT}. Tekan Ctrl+C untuk berhenti.")
    HTTPServer(("0.0.0.0", PORT), Handler).serve_forever()
