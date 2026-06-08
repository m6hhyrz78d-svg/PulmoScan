# Bagian 4 — Desain Sistem (Diagram UML)

> Bagian laporan untuk proyek **PulmoScan — Lung Cancer CT-Scan Classifier**.
> Diagram ditulis dalam sintaks **Mermaid** sehingga tampil otomatis di GitHub.

## 4.1 Use-Case Diagram

Menggambarkan interaksi antara pengguna dengan fungsi-fungsi utama sistem.

```mermaid
flowchart LR
  pengguna((Pengguna))
  subgraph PulmoScan
    u1([Unggah citra CT scan])
    u2([Lihat kelas & confidence])
    u3([Lihat probabilitas 4 kelas])
    u4([Cek status model])
  end
  pengguna --- u1
  pengguna --- u2
  pengguna --- u3
  pengguna --- u4
```

**Aktor:** Pengguna (mahasiswa/peneliti).
**Use case utama:** mengunggah citra, melihat hasil klasifikasi beserta tingkat
keyakinan, melihat probabilitas seluruh kelas, dan memeriksa status kesiapan model.

## 4.2 Sequence Diagram — Alur Prediksi

Menggambarkan urutan proses ketika pengguna mengunggah satu citra hingga
menerima hasil klasifikasi.

```mermaid
sequenceDiagram
    actor U as Pengguna
    participant F as Frontend
    participant A as API (FastAPI)
    participant M as Model Service
    participant V as VGG-16

    U->>F: Pilih & unggah citra CT scan
    F->>A: POST /api/predict (berkas)
    A->>A: Validasi tipe & ukuran berkas
    A->>M: predict(image_bytes)
    M->>M: Preprocess (RGB, resize 224x224, /255)
    M->>V: predict(batch)
    V-->>M: Probabilitas 4 kelas
    M-->>A: Kelas, confidence, probabilitas
    A-->>F: Respons JSON
    F-->>U: Tampilkan hasil & bar probabilitas
```

Penanganan kesalahan: bila validasi gagal, API mengembalikan kode status yang
sesuai (415 tipe salah, 413 terlalu besar, 503 model belum siap) sebelum
mencapai Model Service.

## 4.3 Class Diagram — Struktur Backend

Menggambarkan kelas-kelas utama pada backend dan hubungannya, sesuai arsitektur
berlapis aplikasi.

```mermaid
classDiagram
    class LungCancerClassifier {
      -_model
      +is_ready: bool
      +load()
      +preprocess(image_bytes) ndarray
      +predict(image_bytes) dict
    }
    class PredictionResponse {
      +predicted_class: str
      +confidence: float
      +description: str
      +probabilities: List~ClassProbability~
    }
    class ClassProbability {
      +label: str
      +probability: float
    }
    class HealthResponse {
      +status: str
      +model_loaded: bool
      +app_version: str
    }
    class Config {
      +IMG_SIZE
      +CLASS_LABELS
      +MODEL_PATH
    }
    PredictionResponse "1" o-- "4" ClassProbability
    LungCancerClassifier ..> Config : memakai
    LungCancerClassifier ..> PredictionResponse : menghasilkan
```

---

## Yang perlu dilengkapi sebelum dikumpulkan

1. Tempel diagram yang sama (atau ekspor sebagai gambar) ke laporan Notion
   beserta penjelasan tiap diagram.
2. Tambahkan deskripsi singkat tiap *use case* dalam tabel bila diminta format
   UML yang lebih formal.
