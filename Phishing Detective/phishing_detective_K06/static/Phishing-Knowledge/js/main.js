// Slot gambar: jika file belum ada, tampilkan nama file yang harus disediakan
function pasangSlot(img){
  const kosong = () => img.parentElement.classList.add("kosong");
  img.addEventListener("error", kosong);
  if (img.complete && !img.naturalWidth) kosong();
}

// BERANDA: kartu, kategori, pencarian
const grid = document.querySelector("#grid");
if (grid) {
  const cari = document.querySelector("#cari");
  let kategori = "Semua";
  function tampilkan(){
    const kata = cari.value.trim().toLowerCase();
    const hasil = MATERI.filter(m => (kategori === "Semua" || m.kategori === kategori) &&
      (m.judul + " " + m.deskripsi + " " + m.kategori).toLowerCase().includes(kata));
    grid.innerHTML = hasil.map(m => {
      const tag = m.siap ? "a" : "div";
      return `<${tag} class="kartu" ${m.siap ? `href="materi/${m.file}"` : ""}>
        <span class="slot rasio-169" style="display:block" data-file="${m.gambar}"><img src="assets/images/${m.gambar}" alt="Thumbnail ${m.judul}"></span>
        <span class="isi"><small>${m.kategori}${m.siap ? "" : " · Segera hadir"}</small><h3>${m.judul}</h3><p>${m.deskripsi}</p></span></${tag}>`;
    }).join("") || "<p class='redup'>Materi tidak ditemukan.</p>";
    grid.querySelectorAll("img").forEach(pasangSlot);
  }
  const baris = document.querySelector("#kategori");
  ["Semua", ...new Set(MATERI.map(m => m.kategori))].forEach(nama => {
    const b = document.createElement("button");
    b.textContent = nama;
    b.setAttribute("aria-pressed", nama === kategori);
    b.onclick = () => {
      kategori = nama;
      baris.querySelectorAll("button").forEach(x => x.setAttribute("aria-pressed", x === b));
      tampilkan();
    };
    baris.append(b);
  });
  cari.addEventListener("input", tampilkan);
  tampilkan();
}

// ARTIKEL: daftar isi dan tombol sebelumnya/berikutnya dibuat otomatis
const isi = document.querySelector("#isi");
if (isi) {
  isi.querySelectorAll("h2").forEach((h, i) => {
    h.id ||= "bagian-" + (i + 1);
    const li = document.createElement("li");
    const a = document.createElement("a");
    a.href = "#" + h.id;
    a.textContent = h.textContent;
    li.append(a);
    document.querySelector("#daftar-isi").append(li);
  });
  const siap = MATERI.filter(m => m.siap);
  const i = siap.findIndex(m => m.file === location.pathname.split("/").pop());
  const tautan = (m, teks) => m ? `<a href="${m.file}">${teks}: ${m.judul}</a>` : "<span></span>";
  if (i >= 0) document.querySelector("#lanjut").innerHTML = tautan(siap[i-1], "← Sebelumnya") + tautan(siap[i+1], "Berikutnya →");
}
document.querySelectorAll(".slot img").forEach(pasangSlot);
