"""Application configuration.

Centralises all tunable settings so the rest of the codebase never
hard-codes paths, labels, or magic numbers. Values can be overridden
with environment variables, which keeps the app deployment-friendly
(local, Docker, or a cloud host) without touching the source.
"""
import os
from pathlib import Path

# --- Paths -------------------------------------------------------------
BASE_DIR = Path(__file__).resolve().parent.parent
STATIC_DIR = BASE_DIR / "static"

# Where the trained Keras model lives. Drop your VGG-16 file here, or
# point MODEL_PATH at another location.
MODEL_PATH = Path(
    os.getenv("MODEL_PATH", BASE_DIR / "models" / "vgg16_lung_cancer.keras")
)

# --- Model / inference -------------------------------------------------
# Input size the VGG-16 was trained on.
IMG_SIZE = (224, 224)

# Rescale factor used during training (rescale=1./255).
RESCALE = 1.0 / 255.0

# Class index -> human-readable label.
# Order MUST match the alphabetical order Keras' flow_from_directory
# assigned during training:
#   adenocarcinoma = 0, large.cell = 1, normal = 2, squamous = 3
CLASS_LABELS = [
    "Adenocarcinoma",
    "Large Cell Carcinoma",
    "Normal",
    "Squamous Cell Carcinoma",
]

# Short clinical note shown alongside each class in the UI.
CLASS_DESCRIPTIONS = {
    "Adenocarcinoma": "Most common non-small-cell lung cancer; arises in glandular cells.",
    "Large Cell Carcinoma": "Aggressive non-small-cell type that can appear anywhere in the lung.",
    "Normal": "No malignant pattern detected in the scan.",
    "Squamous Cell Carcinoma": "Non-small-cell type commonly linked to the central airways.",
}

# --- Upload validation -------------------------------------------------
ALLOWED_CONTENT_TYPES = {"image/jpeg", "image/png", "image/jpg", "image/webp"}
MAX_UPLOAD_BYTES = 8 * 1024 * 1024  # 8 MB

# --- App metadata ------------------------------------------------------
APP_NAME = "PulmoScan"
APP_VERSION = "1.0.0"
APP_DESCRIPTION = (
    "Lung cancer CT-scan classification service powered by a fine-tuned VGG-16 model."
)
