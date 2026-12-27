// DAFTAR MATERI. Urutan di sini = urutan kartu dan tombol sebelumnya/berikutnya.
// Artikel baru: tambah satu baris. "siap: false" membuat kartunya belum bisa diklik.
// SLOT GAMBAR (thumbnail 16:9): simpan di assets/images/ dengan nama pada "gambar".
const MATERI = [
  // Cari: orang membaca pesan mencurigakan di ponsel
  {file:"pengertian.html", gambar:"thumb-pengertian.jpg", kategori:"Dasar Teori", judul:"Memahami Phishing", deskripsi:"Definisi, sejarah, dan alasan phishing menjadi ancaman.", siap:true},
  // Cari: beberapa kanal serangan (email, SMS, telepon, QR)
  {file:"jenis-phishing.html", gambar:"thumb-jenis.png", kategori:"Jenis dan Karakteristik", judul:"Ragam Wajah Phishing", deskripsi:"Klasifikasi serangan dari email hingga kode QR.", siap:true},
  // Cari: kaca pembesar di atas email
  {file:"ciri-ciri.html", gambar:"thumb-ciri.jpg", kategori:"Jenis dan Karakteristik", judul:"Membaca Tanda Bahaya", deskripsi:"Karakteristik dan ciri pesan phishing.", siap:true},
  // Cari: diagram alur atau siklus
  {file:"cara-kerja.html", gambar:"thumb-cara-kerja.png", kategori:"Mekanisme Phishing", judul:"Anatomi Serangan Phishing", deskripsi:"Siklus dari umpan hingga penyalahgunaan data.", siap:true},
  // Cari: ilustrasi manipulasi psikologis
  {file:"social-engineering.html", gambar:"thumb-social.jpg", kategori:"Dasar Teori", judul:"Social Engineering", deskripsi:"Fondasi psikologis di balik phishing.", siap:true},
  // Cari: rekening atau data yang terancam
  {file:"dampak-risiko.html", gambar:"thumb-dampak.jpg", kategori:"Analisis dan Studi Kasus", judul:"Dampak dan Risiko", deskripsi:"Akibat phishing bagi individu dan organisasi.", siap:true},
  // Cari: perisai, kunci keamanan, atau MFA
  {file:"pencegahan.html", gambar:"thumb-pencegahan.jpg", kategori:"Pencegahan dan Keamanan", judul:"Mengenali dan Mencegah", deskripsi:"Kebiasaan aman dan perlindungan akun.", siap:true},
  // Cari: orang menghubungi layanan bank
  {file:"langkah-korban.html", gambar:"thumb-korban.png", kategori:"Pencegahan dan Keamanan", judul:"Ketika Menjadi Korban", deskripsi:"Respons cepat dan kanal pelaporan.", siap:true},
  // Cari: arsip, dokumen, atau berita insiden siber
  {file:"contoh-kasus.html", gambar:"thumb-kasus.jpg", kategori:"Analisis dan Studi Kasus", judul:"Studi Kasus Nyata", deskripsi:"Lima insiden di dunia dan Indonesia.", siap:true},
  // Cari: peta atau matriks teknik serangan
  {file:"mitre-attack.html", gambar:"thumb-mitre.jpg", kategori:"Mekanisme Phishing", judul:"Phishing dalam MITRE ATT&CK", deskripsi:"Memetakan teknik dan subtekniknya.", siap:true}
];
