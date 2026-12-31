/*
  script.js = "penghubung" antara tampilan dan Python.

  Alur data:
  1. Pengguna menekan tombol Analisis  -> JavaScript membaca isi kotak pesan
  2. fetch() mengirim pesan ke Flask   -> alamat /api/analisis
  3. Flask memanggil Skenario.py       -> Python menghitung skor
  4. Flask mengirim hasil (JSON) balik -> JavaScript menampilkannya di halaman
*/

// 1. MENGAMBIL ELEMEN HTML ------------------------------------------------
// getElementById = mencari elemen HTML berdasarkan id-nya.
const scanForm = document.getElementById("scanForm");
const messageInput = document.getElementById("messageInput");
const analyzeButton = document.getElementById("analyzeButton");
const scenarioSelect = document.getElementById("scenarioSelect");
const resultCard = document.getElementById("resultCard");
const formError = document.getElementById("formError");
const charCount = document.getElementById("charCount");

// Pasangan status dari Python -> nama kelas CSS dan warna diagram donat.
// (kelas safe/warning/danger sudah ada di style.css)
const TAMPILAN_STATUS = {
  AMAN:      { kelas: "safe",    warna: "#24B987" },
  WASPADA:   { kelas: "warning", warna: "#E9AD43" },
  BERBAHAYA: { kelas: "danger",  warna: "#EF5350" }
};

// Kode pseudonim pengguna (P01, P02, ...) dari server. Disimpan di sessionStorage
// agar tetap sama selama tab dibuka, dan berganti saat tab/browser ditutup.
let kodePengguna = null;

async function ambilKode() {
  try {
    kodePengguna = sessionStorage.getItem("kodePengguna");
    if (!kodePengguna) {
      const response = await fetch("/api/kode", { method: "POST" });
      kodePengguna = (await response.json()).kode;
      sessionStorage.setItem("kodePengguna", kodePengguna);
    }
    const label = document.getElementById("kodePengguna");
    if (label) { label.textContent = "Kode pengguna: " + kodePengguna; }
  } catch (error) {
    console.error("Gagal mengambil kode pengguna:", error);
  }
}

// 2. FUNGSI BANTU ---------------------------------------------------------
// Mengubah karakter khusus agar pesan tidak dianggap kode HTML (keamanan).
function escapeHtml(text) {
  return text
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;");
}

// Menyorot frasa mencurigakan memakai tag <mark>.
// Semua frasa digabung jadi satu pola (dipisah tanda "|" artinya "atau"),
// frasa terpanjang didahulukan, lalu teks dibaca satu kali dari awal ke akhir.
function highlight(text, phrases) {
  if (phrases.length === 0) {
    return escapeHtml(text);
  }

  const sorted = phrases.slice().sort(function (a, b) { return b.length - a.length; });
  const escapedPhrases = sorted.map(function (phrase) {
    return phrase.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");   // tanda khusus regex diberi "\"
  });
  // Spasi pada frasa boleh berupa spasi ganda/baris baru (\s+), dan frasa harus
  // berdiri sebagai kata utuh, sama seperti aturan di Skenario.py.
  const pattern = new RegExp(
    "(?<![\\p{L}\\p{N}_])(?:" + escapedPhrases.join("|").replace(/ /g, "\\s+") +
    ")(?![\\p{L}\\p{N}_])", "giu");

  let html = "";
  let lastIndex = 0;
  let match;
  while ((match = pattern.exec(text)) !== null) {
    html += escapeHtml(text.slice(lastIndex, match.index));        // teks sebelum frasa
    html += '<mark class="sus">' + escapeHtml(match[0]) + "</mark>"; // frasa yang disorot
    lastIndex = match.index + match[0].length;
  }
  html += escapeHtml(text.slice(lastIndex));                       // sisa teks
  return html;
}

function updateCount() {
  charCount.textContent = messageInput.value.length + " / 5000";
}

// 3. MENAMPILKAN HASIL DARI PYTHON ----------------------------------------
// "data" adalah hasil analisis_detail() dari Skenario.py (sudah jadi JSON).
function showResult(pesan, data) {
  const tampilan = TAMPILAN_STATUS[data.status];

  // Label status
  const label = document.getElementById("statusLabel");
  label.textContent = data.status;
  label.className = "status-label " + tampilan.kelas;

  // Pesan dengan frasa tersorot (frasa diambil dari hasil Python)
  const phrases = data.alasan.map(function (item) { return item.kata_kunci; });
  document.getElementById("checkedMessage").innerHTML = highlight(pesan, phrases);

  // Skor dan diagram donat
  document.getElementById("scoreText").textContent = data.skor;
  const donut = document.getElementById("riskDonut");
  donut.style.setProperty("--skor", data.skor);
  donut.style.setProperty("--warna", tampilan.warna);
  document.querySelectorAll("#riskLegend li").forEach(function (item) {
    item.classList.toggle("aktif", item.dataset.status === data.status);
  });

  // Jika jumlah bobot melebihi 100, beri tahu bahwa skornya dibatasi
  const capNote = document.getElementById("capNote");
  if (data.skor_sebelum_batas > data.skor) {
    capNote.textContent = "Total bobot " + data.skor_sebelum_batas + ", skor dibatasi maksimal 100.";
  } else {
    capNote.textContent = "";
  }

  // Kategori: ditemukan atau tidak ditemukan
  document.getElementById("categoryGrid").innerHTML = data.semua_kategori.map(function (nama) {
    const ada = data.alasan.some(function (item) { return item.kategori === nama; });
    return '<div class="category-item ' + (ada ? "found" : "") + '">' + escapeHtml(nama) +
           '<span class="state">' + (ada ? "Ditemukan" : "Tidak ditemukan") + "</span></div>";
  }).join("");

  // Daftar indikator yang ditemukan
  const list = document.getElementById("indicatorList");
  if (data.alasan.length === 0) {
    list.innerHTML = "<li>Tidak ada indikator yang ditemukan dalam daftar.</li>";
  } else {
    list.innerHTML = data.alasan.map(function (item) {
      return "<li><span>" + escapeHtml(item.kata_kunci) +
             '<span class="cat">' + escapeHtml(item.kategori) + "</span></span>" +
             '<span class="point">+' + item.bobot + "</span></li>";
    }).join("");
  }

  document.getElementById("recommendationText").textContent = data.rekomendasi;

  resultCard.classList.add("show");
  resultCard.scrollIntoView({ behavior: "smooth", block: "start" });
}

// 4. MENGIRIM PESAN KE FLASK ----------------------------------------------
// "async/await" = menunggu jawaban server tanpa membuat halaman macet.
async function analyzeMessage(pesan) {
  // Pengguna harus menebak dulu sebelum melihat hasil
  const dipilih = document.querySelector('input[name="tebakan"]:checked');
  if (!dipilih) {
    formError.textContent = "Pilih dulu tebakanmu: Aman, Waspada, atau Berbahaya.";
    return;
  }
  const tebakan = dipilih.value;
  analyzeButton.disabled = true;
  analyzeButton.textContent = "Menganalisis...";
  formError.textContent = "";

  try {
    const response = await fetch("/api/analisis", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ pesan: pesan, kode: kodePengguna, tebakan: tebakan })   // data dikirim dalam bentuk JSON
    });
    const data = await response.json();

    if (!response.ok) {
      // Flask membalas error (misalnya pesan kosong); tampilkan alasannya
      formError.textContent = data.error;
      return;
    }
    showResult(pesan, data);
    document.getElementById("guessResult").textContent = tebakan === data.status
      ? "Tebakanmu tepat: " + tebakan + ". Lihat alasannya di bawah."
      : "Tebakanmu " + tebakan + ", hasil sistem " + data.status + ". Lihat alasannya di bawah.";
    dipilih.checked = false;   // pesan berikutnya ditebak lagi dari awal
  } catch (error) {
  console.error("Kesalahan komunikasi:", error);

  formError.textContent =
    "Terjadi kesalahan saat menghubungi server: " + error.message;
  } finally {
    analyzeButton.disabled = false;
    analyzeButton.textContent = "Analisis Pesan";
  }
}

// 5. MENGISI PILIHAN SKENARIO DARI scenarios.json (lewat Flask) -----------
let daftarSkenario = [];

async function loadScenarios() {
  try {
    const response = await fetch("/api/skenario");
    daftarSkenario = await response.json();

    daftarSkenario.forEach(function (skenario, index) {
      const option = document.createElement("option");
      option.value = index;                  // simpan nomor urut skenario
      option.textContent = "Pesan simulasi " + (index + 1);  // judul disembunyikan agar jawaban tidak bocor
      scenarioSelect.appendChild(option);
    });
  } catch (error) {
    console.error("Gagal memuat skenario:", error);
  }
}

// 6. EVENT: reaksi terhadap tombol dan input ------------------------------
// Tombol "Analisis Pesan"
scanForm.addEventListener("submit", function (event) {
  event.preventDefault();   // cegah halaman reload
  const pesan = messageInput.value.trim();
  if (pesan === "") {
    formError.textContent = "Pesan masih kosong. Tempel pesan terlebih dahulu.";
    return;
  }
  analyzeMessage(pesan);
});

// Memilih skenario: isi kotak pesan dengan pesan skenario itu
scenarioSelect.addEventListener("change", function () {
  if (scenarioSelect.value === "") {
    return;
  }
  messageInput.value = daftarSkenario[scenarioSelect.value].pesan;
  formError.textContent = "";
  updateCount();
});

// Tombol Hapus: kosongkan kotak dan sembunyikan hasil
document.getElementById("clearButton").addEventListener("click", function () {
  messageInput.value = "";
  scenarioSelect.value = "";
  formError.textContent = "";
  resultCard.classList.remove("show");
  updateCount();
  messageInput.focus();
});

messageInput.addEventListener("input", updateCount);

// 7. DIJALANKAN SAAT HALAMAN DIBUKA ---------------------------------------
loadScenarios();
ambilKode();
