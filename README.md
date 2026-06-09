---
title: PulmoScan
emoji: 🫁
colorFrom: blue
colorTo: green
sdk: docker
app_port: 7860
pinned: false
---

# PulmoScan — Lung Cancer CT-Scan Classifier

A web application that classifies lung CT-scan images into four classes
— **Adenocarcinoma**, **Large Cell Carcinoma**, **Normal**, and
**Squamous Cell Carcinoma** — using a fine-tuned **VGG-16** deep learning
model served through a **FastAPI** backend with a custom web frontend.

> Built as a Software Engineering course project. The focus is the
> engineering process: layered architecture, a documented REST API,
> automated tests, and version-controlled team collaboration.

---

## Architecture

```
                 ┌─────────────────────────────┐
   Browser  ───▶ │  Frontend (HTML/CSS/JS)     │
   (upload)      │  static/                    │
                 └──────────────┬──────────────┘
                                │  POST /api/predict (multipart)
                 ┌──────────────▼──────────────┐
                 │  FastAPI (app/main.py)       │  ◀── routes / validation
                 └──────────────┬──────────────┘
                 ┌──────────────▼──────────────┐
                 │  Model service (app/model.py)│  ◀── preprocess + inference
                 └──────────────┬──────────────┘
                 ┌──────────────▼──────────────┐
                 │  VGG-16 (.keras)             │
                 └─────────────────────────────┘
```

Layers are deliberately separated so each can be tested and explained
independently:

| Layer        | File              | Responsibility                          |
|--------------|-------------------|-----------------------------------------|
| Presentation | `static/`         | Upload UI, preview, results rendering   |
| API          | `app/main.py`     | Routing, input validation, HTTP errors  |
| Schema       | `app/schemas.py`  | Typed request/response contracts        |
| Domain       | `app/model.py`    | Preprocessing + inference               |
| Config       | `app/config.py`   | Paths, labels, constants                |

---

## Quick start

```bash
# 1. create + activate a virtual environment
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate

# 2. install dependencies
pip install -r requirements.txt

# 3. add your trained model
#    place vgg16_lung_cancer.keras inside models/  (see models/README.md)

# 4. run
python run.py
```

Open <http://localhost:8000>. Interactive API docs are at
<http://localhost:8000/docs>.

---

## API

| Method | Endpoint        | Description                                  |
|--------|-----------------|----------------------------------------------|
| `GET`  | `/api/health`   | Service status + whether the model is loaded |
| `POST` | `/api/predict`  | Classify one CT-scan image (multipart form)  |

**Example**

```bash
curl -F "file=@scan.png" http://localhost:8000/api/predict
```

```json
{
  "predicted_class": "Adenocarcinoma",
  "confidence": 0.91,
  "description": "Most common non-small-cell lung cancer; ...",
  "probabilities": [
    {"label": "Adenocarcinoma", "probability": 0.91},
    {"label": "Large Cell Carcinoma", "probability": 0.04},
    {"label": "Normal", "probability": 0.03},
    {"label": "Squamous Cell Carcinoma", "probability": 0.02}
  ]
}
```

---

## Testing

```bash
pytest -v
```

The suite mocks the model, so it runs fast and needs neither the large
`.keras` file nor a GPU. It covers preprocessing, softmax normalization,
the health endpoint, a successful prediction, and rejected/invalid uploads
(unit + integration).

---

## Tech stack

- **Backend:** FastAPI, Uvicorn, Pydantic
- **ML / inference:** TensorFlow / Keras (VGG-16), Pillow, NumPy
- **Frontend:** vanilla HTML/CSS/JS (no framework)
- **Testing:** pytest, Starlette TestClient

---

## Disclaimer

For research and educational purposes only. This is **not** a certified
medical diagnostic device and must not be used for clinical decisions.
