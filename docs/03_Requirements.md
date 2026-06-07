# Bagian 3 — Requirements (Kebutuhan Sistem)

> Bagian laporan untuk proyek **PulmoScan — Lung Cancer CT-Scan Classifier**.

## 3.1 Pendahuluan

Bagian ini mendefinisikan kebutuhan sistem PulmoScan, dibagi menjadi
**kebutuhan fungsional** (apa yang harus dilakukan sistem) dan **kebutuhan
non-fungsional** (bagaimana kualitas sistem dalam melakukannya).

## 3.2 Pengguna Sistem

- **Pengguna umum / mahasiswa / peneliti** — mengunggah citra CT scan dan
  melihat hasil klasifikasi sebagai alat bantu pembelajaran.

> Catatan etis: sistem ini adalah alat bantu (*decision support*), **bukan**
> pengganti diagnosis dokter.

## 3.3 Kebutuhan Fungsional

| Kode | Kebutuhan | Deskripsi |
|------|-----------|-----------|
| FR-1 | Unggah citra | Pengguna dapat mengunggah satu citra CT scan (PNG, JPG, atau WEBP), lewat klik maupun *drag & drop*. |
| FR-2 | Validasi berkas | Sistem memvalidasi tipe dan ukuran berkas (maks. 8 MB) sebelum diproses. |
| FR-3 | Klasifikasi | Sistem mengklasifikasikan citra ke salah satu dari empat kelas: Adenocarcinoma, Large Cell Carcinoma, Normal, Squamous Cell Carcinoma. |
| FR-4 | Tampilkan hasil | Sistem menampilkan kelas prediksi, tingkat keyakinan (*confidence*), dan probabilitas untuk keempat kelas. |
| FR-5 | Layanan API | Sistem menyediakan REST API: `POST /api/predict` untuk prediksi dan `GET /api/health` untuk status. |
| FR-6 | Status model | Sistem menunjukkan apakah model sudah siap (*model ready*). |

## 3.4 Kebutuhan Non-Fungsional

| Kode | Aspek | Kebutuhan |
|------|-------|-----------|
| NFR-1 | Usability | Antarmuka satu halaman yang sederhana; hasil mudah dipahami dalam sekali lihat. |
| NFR-2 | Performance | Setelah model dimuat, prediksi dikembalikan dalam beberapa detik. |
| NFR-3 | Reliability | Penanganan kesalahan yang baik: berkas tidak valid (415), berkas kosong (400), terlalu besar (413), model belum tersedia (503) — masing-masing memberi pesan jelas. |
| NFR-4 | Security & Privacy | Citra diproses di memori dan **tidak** disimpan; ada batas ukuran dan validasi tipe berkas. |
| NFR-5 | Portability | Dapat dijalankan di komputer lokal, Google Colab, atau host lain ber-Python; path model dapat dikonfigurasi lewat `MODEL_PATH`. |
| NFR-6 | Maintainability | Arsitektur berlapis (config, model, schema, routing terpisah) dan disertai pengujian otomatis. |

## 3.5 Contoh User Story (gaya Agile)

- *Sebagai pengguna*, saya ingin mengunggah citra CT scan **agar** mendapat
  klasifikasi otomatis. (FR-1, FR-3)
- *Sebagai pengguna*, saya ingin melihat tingkat keyakinan tiap kelas **agar**
  saya paham seberapa yakin model. (FR-4)
- *Sebagai pengguna*, saya ingin pesan kesalahan yang jelas saat mengunggah
  berkas yang salah **agar** saya tahu cara memperbaikinya. (NFR-3)

## 3.6 Kriteria Penerimaan (Acceptance Criteria)

- Mengunggah citra valid menghasilkan satu kelas prediksi beserta probabilitas
  keempat kelas yang berjumlah ±100%.
- Mengunggah berkas non-gambar ditolak dengan pesan yang sesuai.
- Endpoint `/api/health` mengembalikan status sistem dan kesiapan model.

---

## Yang perlu dilengkapi sebelum dikumpulkan

- Tautkan tiap kebutuhan ke kriteria penilaian dan ke fitur nyata di kode.
- Tambahkan tabel telusur (*traceability*) antara FR/NFR dan kasus uji di
  bagian Testing.
