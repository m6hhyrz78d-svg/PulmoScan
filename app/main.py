"""FastAPI application entry point.

Wires together the routes, static frontend, and model service. Keeping
route handlers small and delegating real work to the model service is a
deliberate separation-of-concerns choice (presentation vs. domain logic).
"""
import logging

from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app import config
from app.model import classifier
from app.schemas import HealthResponse, PredictionResponse

logging.basicConfig(level=logging.INFO)

app = FastAPI(
    title=config.APP_NAME,
    version=config.APP_VERSION,
    description=config.APP_DESCRIPTION,
)

# CORS is permissive for development; tighten allow_origins before any
# real deployment.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


# --- API routes --------------------------------------------------------
@app.get("/api/health", response_model=HealthResponse, tags=["system"])
def health() -> HealthResponse:
    """Liveness/readiness probe. Reports whether the model is loaded."""
    return HealthResponse(
        status="ok",
        model_loaded=classifier.is_ready,
        app_version=config.APP_VERSION,
    )


@app.post("/api/predict", response_model=PredictionResponse, tags=["inference"])
async def predict(file: UploadFile = File(...)) -> PredictionResponse:
    """Classify a single CT-scan image."""
    if file.content_type not in config.ALLOWED_CONTENT_TYPES:
        raise HTTPException(
            status_code=415,
            detail=f"Unsupported file type '{file.content_type}'. "
            "Upload a JPEG, PNG, or WEBP image.",
        )

    image_bytes = await file.read()
    if len(image_bytes) == 0:
        raise HTTPException(status_code=400, detail="Uploaded file is empty.")
    if len(image_bytes) > config.MAX_UPLOAD_BYTES:
        raise HTTPException(status_code=413, detail="File too large (max 8 MB).")

    try:
        result = classifier.predict(image_bytes)
    except FileNotFoundError as exc:
        # Model not deployed yet -> service unavailable, not a client error.
        raise HTTPException(status_code=503, detail=str(exc))
    except Exception as exc:  # noqa: BLE001 - surface a clean error to the client
        logging.exception("Prediction failed")
        raise HTTPException(status_code=500, detail="Failed to process image.") from exc

    return PredictionResponse(**result)


# --- Frontend ----------------------------------------------------------
@app.get("/", include_in_schema=False)
def index() -> FileResponse:
    return FileResponse(config.STATIC_DIR / "index.html")


# Serve CSS/JS/assets. Mounted last so it doesn't shadow API routes.
app.mount("/", StaticFiles(directory=config.STATIC_DIR), name="static")
