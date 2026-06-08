# Bagian 5 — Risk Analysis & Security

> Bagian laporan untuk proyek **PulmoScan — Lung Cancer CT-Scan Classifier**.

## 5.1 Pendahuluan

Bagian ini mengidentifikasi risiko yang dihadapi proyek PulmoScan beserta
mitigasinya, lalu membahas aspek keamanan aplikasi serta pertimbangan etika.
Tujuannya: menunjukkan bahwa tim memikirkan tidak hanya *fitur yang berjalan*
tetapi juga *apa yang bisa salah* dan bagaimana menanganinya — pola pikir yang
penting dalam rekayasa perangkat lunak.

Risiko dikelompokkan dalam empat kategori utama:

- **Teknis** — kegagalan model, performa, kompatibilitas.
- **Proses** — jadwal, kolaborasi, lingkungan kerja.
- **Keamanan** — ancaman terhadap aplikasi dan data.
- **Data & Etika** — kualitas dataset dan implikasi penggunaan.

## 5.2 Risk Register

Tiap risiko dinilai berdasarkan **Likelihood** (kemungkinan terjadi) dan
**Impact** (dampak bila terjadi), dengan skala *Rendah / Sedang / Tinggi*.

| ID | Risiko | Kategori | Likelihood | Impact | Mitigasi |
|----|--------|----------|------------|--------|----------|
| R-01 | File model `.keras` tidak tersedia saat aplikasi dijalankan | Teknis | Sedang | Tinggi | API mengembalikan **503** dengan pesan jelas; `MODEL_PATH` konfigurable; instruksi penempatan model di `models/README.md`; *lazy loading* agar server tetap dapat dijalankan |
| R-02 | Mismatch preprocessing antara training dan inferensi | Teknis | Sedang | Tinggi | Fungsi `preprocess()` terpusat di `ModelService`; tes otomatis memverifikasi shape `(1, 224, 224, 3)` dan rentang `[0, 1]` |
| R-03 | *Out-of-memory* pada GPU saat training atau inferensi | Teknis | Sedang | Sedang | Pipeline `tf.data` *streamed*, *batch size* kecil, *GPU memory growth* diaktifkan; ViT dievaluasi terpisah |
| R-04 | Sesi Google Colab terputus di tengah training | Proses | Tinggi | Sedang | Hasil tiap model langsung ditulis ke `comparison_results.json` secara inkremental, sehingga *crash* tidak membatalkan eksperimen sebelumnya |
| R-05 | Unggahan berkas berbahaya (oversized, tipe salah, gambar rusak) | Keamanan | Sedang | Tinggi | Validasi *content-type* (*whitelist* JPEG/PNG/WEBP), batas **8 MB**, dekode lewat Pillow (memvalidasi format), penolakan berkas kosong dengan kode HTTP yang sesuai |
| R-06 | DoS / *flooding* pada endpoint `/api/predict` | Keamanan | Rendah–Sedang | Sedang | Saat ini dibatasi oleh sumber daya server; rekomendasi: tambahkan *rate limiting* (mis. `slowapi`) sebelum *deployment* publik |
| R-07 | *Information disclosure* lewat pesan kesalahan internal | Keamanan | Rendah | Sedang | Pesan error generik dikirim ke klien; detail teknis hanya di log internal (lihat `logging.exception` di `app/main.py`) |
| R-08 | Pengguna salah menganggap hasil prediksi sebagai diagnosis medis | Etika | Tinggi | Tinggi | *Disclaimer* eksplisit di antarmuka dan README; framing sebagai *decision support*, bukan alat diagnostik tersertifikasi |
| R-09 | Bias model karena dataset kecil (±1.000 citra) dan tidak representatif | Data / Etika | Tinggi | Tinggi | Transparansi keterbatasan di laporan & presentasi; metrik per-kelas dilaporkan; tidak digunakan untuk keputusan klinis nyata |
| R-10 | Kontribusi antar-anggota tim tidak merata | Proses | Sedang | Sedang | Pembagian tugas via *branch* + Pull Request; *peer review* sebelum *merge*; daftar kontribusi tiap anggota di laporan |
| R-11 | Konflik dependensi / ketidakcocokan versi Python | Teknis | Sedang | Sedang | `requirements.txt` dengan versi tepin; dokumentasi versi Python yang didukung (3.11–3.12); *virtual environment* per proyek |
| R-12 | Aplikasi tanpa autentikasi (akses terbuka) | Keamanan | T/A (didesain terbuka untuk akademik) | Sedang | Untuk produksi: tambahkan autentikasi dan otorisasi pengguna; untuk demo akademik, akses terbuka masih dapat diterima |

### Matriks Prioritas

Berdasarkan kombinasi Likelihood × Impact, risiko prioritas tertinggi adalah:

- **R-08 (salah persepsi diagnostik)** dan **R-09 (bias dataset)** — keduanya
  Tinggi/Tinggi, sehingga ditangani dengan *disclaimer* eksplisit dan
  transparansi keterbatasan.
- **R-01 (model tidak tersedia)** dan **R-05 (unggahan berbahaya)** —
  Sedang/Tinggi, ditangani lewat penanganan error dan validasi input yang ketat.
- Risiko lain berprioritas sedang–rendah, namun tetap dimitigasi.

## 5.3 Keamanan Aplikasi

### 5.3.1 Praktik Keamanan yang Sudah Diterapkan

PulmoScan menerapkan beberapa kontrol keamanan sebagai bagian dari desainnya:

1. **Validasi input ketat.** Tipe berkas dibatasi pada *whitelist*
   (`image/jpeg`, `image/png`, `image/webp`); berkas non-gambar ditolak dengan
   **HTTP 415**.
2. **Batas ukuran unggahan.** Maksimum **8 MB** untuk mencegah pengiriman
   berkas besar yang dapat menyebabkan *out-of-memory*; pelanggaran direspons
   dengan **HTTP 413**.
3. **Penolakan berkas kosong.** Berkas dengan ukuran 0 byte direspons
   **HTTP 400** sebelum diproses lebih lanjut.
4. **Pemrosesan citra di memori, tanpa penyimpanan.** Citra unggahan tidak
   ditulis ke disk — mengurangi risiko kebocoran data pasien atau penumpukan
   berkas di server.
5. **Pesan error generik ke klien.** Detail teknis (stack trace) hanya
   dicatat di log internal lewat `logging.exception`, tidak dikirimkan ke
   pengguna.
6. **Konfigurasi via variabel lingkungan.** Tidak ada rahasia atau path
   *hard-coded*; lokasi model dapat diatur lewat `MODEL_PATH`.
7. **Arsitektur berlapis.** Pemisahan *config*, *model service*, *schema*,
   dan *routing* mempersempit dampak bila ada cacat keamanan di satu lapisan.

### 5.3.2 Pemodelan Ancaman (Threat Model)

| Ancaman | Vektor | Status |
|---------|--------|--------|
| Unggahan berkas berukuran besar untuk menghabiskan memori | `/api/predict` | Dimitigasi (batas 8 MB) |
| Unggahan berkas non-gambar (mis. teks/eksekutabel) | `/api/predict` | Dimitigasi (validasi tipe) |
| Gambar berformat rusak yang memicu *crash* Pillow | `/api/predict` | Dimitigasi (`try/except` umum mengembalikan 500 terkontrol) |
| Pengiriman *request* berulang-ulang (DoS sederhana) | `/api/predict` | **Belum dimitigasi** — rekomendasi: *rate limiting* |
| Akses tanpa autentikasi | Seluruh endpoint | Disengaja untuk demo akademik — perlu autentikasi sebelum produksi |
| CORS terbuka | Seluruh endpoint | Disengaja untuk pengembangan; perlu dipersempit sebelum produksi |

### 5.3.3 Rekomendasi Keamanan untuk Produksi

Bila aplikasi akan dideploy ke lingkungan nyata, perlu ditambahkan:

- **Rate limiting** per IP/pengguna (mis. `slowapi`).
- **Autentikasi & otorisasi** pengguna.
- **CORS** yang ketat (hanya *origin* tepercaya).
- **HTTPS / TLS** wajib.
- **Audit logging** untuk seluruh prediksi medis.
- **Manajemen rahasia** (mis. Secrets Manager) bila ada konfigurasi sensitif.

## 5.4 Privasi Data & Etika

### 5.4.1 Sensitivitas Data Medis

Citra CT scan paru-paru termasuk **data medis sensitif**. Walaupun PulmoScan
tidak menyimpan berkas yang diunggah, beberapa prinsip tetap berlaku:

- **Minimal data**: hanya memproses citra yang dibutuhkan, tidak menyimpan.
- **Transparansi**: pengguna mengetahui apa yang dilakukan sistem terhadap
  berkasnya.
- **Tidak ada tautan ke identitas**: aplikasi tidak mengaitkan citra dengan
  identitas pasien.

### 5.4.2 Decision Support vs. Diagnosis

PulmoScan adalah alat bantu (*decision-support*) untuk pembelajaran dan
penelitian, **bukan** alat diagnosis tersertifikasi. Hal ini dinyatakan secara
eksplisit di antarmuka (*footer*: "Research & educational use only — not a
medical diagnostic device.") dan di seluruh dokumentasi.

### 5.4.3 Keterbatasan Dataset dan Bias

Dataset yang digunakan terdiri dari ±1.000 citra dengan empat kelas. Ukuran
ini relatif kecil untuk pemodelan medis, sehingga model:

- Dapat memiliki **bias** terhadap kondisi pencitraan tertentu (mesin, dosis,
  populasi pasien).
- Mungkin **kurang generalisasi** pada data dari rumah sakit lain.
- **Tidak mewakili variasi populasi global**.

Keterbatasan ini disampaikan secara terbuka di laporan, presentasi, dan
antarmuka.

## 5.5 Rencana Pengembangan Berikutnya

Risiko yang belum sepenuhnya tertangani menjadi *backlog* untuk versi berikutnya:

- Menambahkan **rate limiting** dan **autentikasi**.
- Menyusun **audit log** prediksi.
- Memperluas dataset dengan sumber lain dan validasi lintas-rumah-sakit.
- Validasi klinis sebelum penggunaan nyata apa pun.

## 5.6 Pemetaan ke Rubrik Penilaian

| Sub-kriteria rubrik | Bukti dari bagian ini |
|---------------------|------------------------|
| Identifikasi risiko | Bagian 5.2 (risk register 12 entri) |
| Analisis risiko (likelihood × impact) | Bagian 5.2 + matriks prioritas |
| Mitigasi risiko | Kolom *Mitigasi* di risk register; bagian 5.3.3 |
| Keamanan aplikasi | Bagian 5.3 (kontrol terimplementasi + threat model) |
| Etika | Bagian 5.4 (privasi, *decision-support*, bias) |
