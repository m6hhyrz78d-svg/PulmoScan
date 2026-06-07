"""Model service layer.

Encapsulates everything about the VGG-16 model: lazy loading, image
pre-processing, and inference. The rest of the application talks to a
single ``classifier`` instance and never imports TensorFlow directly,
which keeps the API layer thin and the model swappable.
"""
from __future__ import annotations

import io
import logging
from typing import Optional

import numpy as np
from PIL import Image

from app import config

logger = logging.getLogger(__name__)


class LungCancerClassifier:
    """Thin wrapper around the trained Keras VGG-16 model."""

    def __init__(self) -> None:
        self._model = None  # loaded lazily on first use

    # -- lifecycle ------------------------------------------------------
    @property
    def is_ready(self) -> bool:
        return self._model is not None

    def load(self) -> None:
        """Load the model from disk.

        Uses ``compile=False`` because the model was trained with a
        custom ``f1_metric`` that Keras cannot deserialize at load time.
        We only need the forward pass for inference, so skipping the
        optimizer/metrics is both safe and faster.
        """
        if self._model is not None:
            return

        if not config.MODEL_PATH.exists():
            raise FileNotFoundError(
                f"Model file not found at {config.MODEL_PATH}. "
                "Place your trained VGG-16 .keras file there or set MODEL_PATH."
            )

        # Imported here so the web server can start even if TensorFlow is
        # slow to import, and so unit tests can mock this method.
        from tensorflow.keras.models import load_model

        logger.info("Loading model from %s", config.MODEL_PATH)
        self._model = load_model(config.MODEL_PATH, compile=False)
        logger.info("Model loaded successfully.")

    # -- preprocessing --------------------------------------------------
    @staticmethod
    def preprocess(image_bytes: bytes) -> np.ndarray:
        """Turn raw image bytes into a model-ready batch.

        Mirrors the training pipeline exactly:
        RGB -> resize 224x224 -> scale to [0, 1] -> add batch dim.
        """
        image = Image.open(io.BytesIO(image_bytes)).convert("RGB")
        image = image.resize(config.IMG_SIZE)
        array = np.asarray(image, dtype=np.float32) * config.RESCALE
        return np.expand_dims(array, axis=0)  # shape (1, 224, 224, 3)

    # -- inference ------------------------------------------------------
    def predict(self, image_bytes: bytes) -> dict:
        """Run a single prediction and return a structured result."""
        if self._model is None:
            self.load()

        batch = self.preprocess(image_bytes)
        raw = self._model.predict(batch, verbose=0)[0]
        probabilities = self._to_probabilities(raw)

        top_index = int(np.argmax(probabilities))
        top_label = config.CLASS_LABELS[top_index]

        return {
            "predicted_class": top_label,
            "confidence": round(float(probabilities[top_index]), 4),
            "description": config.CLASS_DESCRIPTIONS.get(top_label, ""),
            "probabilities": [
                {
                    "label": config.CLASS_LABELS[i],
                    "probability": round(float(p), 4),
                }
                for i, p in enumerate(probabilities)
            ],
        }

    @staticmethod
    def _to_probabilities(raw: np.ndarray) -> np.ndarray:
        """Ensure outputs are a valid probability distribution.

        If the model's final layer already applies softmax the values
        sum to ~1 and are returned as-is; otherwise we apply softmax to
        logits so the confidence scores remain meaningful.
        """
        raw = np.asarray(raw, dtype=np.float64)
        if np.all(raw >= 0) and abs(raw.sum() - 1.0) < 1e-3:
            return raw
        exp = np.exp(raw - np.max(raw))
        return exp / exp.sum()


# Single shared instance used across the app.
classifier = LungCancerClassifier()
