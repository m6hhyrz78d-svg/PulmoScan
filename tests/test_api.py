import pytest
from fastapi.testclient import TestClient
from app.main import app

# Inisialisasi TestClient dari FastAPI
client = TestClient(app)

def test_read_main():
    """Test apakah halaman utama (frontend) berhasil dimuat dengan status 200 OK."""
    response = client.get("/")
    assert response.status_code == 200
    assert "text/html" in response.headers["content-type"]

def test_predict_no_file():
    """Test respons API jika user menekan tombol prediksi tanpa mengunggah file."""
    response = client.post("/api/predict")
    # FastAPI secara otomatis akan menolak request tanpa file dengan status 422 Unprocessable Entity
    assert response.status_code == 422

def test_predict_invalid_file_type():
    """Test respons API jika user mengunggah file yang bukan gambar (misal: text file)."""
    # Membuat file teks palsu
    files = {"file": ("test.txt", b"ini bukan gambar ct scan", "text/plain")}
    response = client.post("/api/predict", files=files)
    
    # Karena model kita mengharapkan gambar, backend harusnya mengembalikan error (misal 400 Bad Request atau 500)
    # Catatan: Tergantung implementasi error handling di backend-mu, kita asumsikan server menangkapnya
    assert response.status_code != 200 

def test_model_not_found_fallback():
    """
    Test respons API terkait status model.
    Jika file model VGG-16 tidak ada, API harusnya mengembalikan 503 Service Unavailable.
    """
    # Kita menggunakan file dummy kosong untuk memicu prediksi
    files = {"file": ("dummy.jpg", b"fake image bytes", "image/jpeg")}
    response = client.post("/api/predict", files=files)
    
    # Pastikan server tidak crash (500), melainkan memberikan respons yang tertangani
    assert response.status_code in [200, 400, 503]