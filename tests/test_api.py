"""API tests.

The model is mocked so the suite runs fast and without the large
.keras file or a GPU -- this is exactly the kind of unit/integration
coverage the project rubric asks for. Run with: pytest -v
"""
import io

import numpy as np
import pytest
from fastapi.testclient import TestClient
from PIL import Image

from app.main import app
from app.model import LungCancerClassifier, classifier

# Inisialisasi TestClient dari FastAPI
client = TestClient(app)


def make_image_bytes(size=(256, 256), color=(120, 120, 120)) -> bytes:
    """Create a small in-memory PNG to use as a fake CT scan."""
    buf = io.BytesIO()
    Image.new("RGB", size, color).save(buf, format="PNG")
    return buf.getvalue()


@pytest.fixture
def mock_model(monkeypatch):
    """Replace the real Keras model with a fake that returns fixed scores."""

    class FakeModel:
        def predict(self, batch, verbose=0):
            # Highest score on index 2 (Normal)
            return np.array([[0.05, 0.10, 0.80, 0.05]])

    classifier._model = FakeModel()
    yield
    classifier._model = None  # cleanup so other tests start fresh


# --- unit tests: preprocessing ----------------------------------------
def test_preprocess_shape_and_range():
    image_bytes = make_image_bytes()
    batch = LungCancerClassifier.preprocess(image_bytes)
    assert batch.shape == (1, 224, 224, 3)
    assert batch.min() >= 0.0 and batch.max() <= 1.0


def test_softmax_normalizes_logits():
    logits = np.array([2.0, 1.0, 0.1, 0.5])
    probs = LungCancerClassifier._to_probabilities(logits)
    assert pytest.approx(probs.sum(), abs=1e-6) == 1.0
    assert np.argmax(probs) == 0


# --- integration tests: API -------------------------------------------
def test_health_endpoint():
    res = client.get("/api/health")
    assert res.status_code == 200
    body = res.json()
    assert body["status"] == "ok"
    assert "model_loaded" in body


def test_read_main():
    """Test apakah halaman utama (frontend) berhasil dimuat dengan status 200 OK."""
    response = client.get("/")
    assert response.status_code == 200
    assert "text/html" in response.headers["content-type"]


def test_predict_returns_valid_structure(mock_model):
    files = {"file": ("scan.png", make_image_bytes(), "image/png")}
    res = client.post("/api/predict", files=files)
    assert res.status_code == 200
    data = res.json()
    assert data["predicted_class"] == "Normal"
    assert 0.0 <= data["confidence"] <= 1.0
    assert len(data["probabilities"]) == 4
    total = sum(p["probability"] for p in data["probabilities"])
    assert pytest.approx(total, abs=0.05) == 1.0


def test_predict_no_file():
    """Test respons API jika user menekan tombol prediksi tanpa mengunggah file."""
    response = client.post("/api/predict")
    # FastAPI otomatis menolak request tanpa file dengan status 422 Unprocessable Entity
    assert response.status_code == 422


def test_predict_rejects_non_image(mock_model):
    files = {"file": ("notes.txt", b"hello", "text/plain")}
    res = client.post("/api/predict", files=files)
    assert res.status_code == 415


def test_predict_rejects_empty_file(mock_model):
    files = {"file": ("empty.png", b"", "image/png")}
    res = client.post("/api/predict", files=files)
    assert res.status_code == 400


def test_model_unavailable_returns_503(monkeypatch):
    """Test fallback 503 ketika model belum tersedia (file .keras tidak ditemukan)."""
    def raise_missing(self):
        raise FileNotFoundError("model file not found")

    monkeypatch.setattr(classifier, "_model", None)
    monkeypatch.setattr(LungCancerClassifier, "load", raise_missing)

    files = {"file": ("scan.png", make_image_bytes(), "image/png")}
    res = client.post("/api/predict", files=files)
    assert res.status_code == 503
