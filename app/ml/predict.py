"""
Headless ML inference for brain tumor detection.
Model expects: (None, 240, 240, 3) RGB, sigmoid output (None, 1).
"""
import cv2
import numpy as np
from PIL import Image
from io import BytesIO
import logging

logger = logging.getLogger(__name__)

TARGET_SIZE = (240, 240)
_model = None


def load_model(model_path: str):
    global _model
    import tensorflow as tf
    _model = tf.keras.models.load_model(model_path)
    logger.info("Model loaded — input %s output %s", _model.input_shape, _model.output_shape)


def _to_bgr(image_bytes: bytes) -> np.ndarray:
    pil = Image.open(BytesIO(image_bytes)).convert("RGB")
    return cv2.cvtColor(np.array(pil), cv2.COLOR_RGB2BGR)


def _preprocess(bgr: np.ndarray) -> np.ndarray:
    """Resize to 240×240, keep 3 channels, normalise to [0,1]."""
    resized = cv2.resize(bgr, TARGET_SIZE)
    rgb = cv2.cvtColor(resized, cv2.COLOR_BGR2RGB)
    return rgb.astype(np.float32) / 255.0


def _run(img_rgb_norm: np.ndarray) -> float:
    """Run single forward pass, return tumour probability."""
    inp = np.expand_dims(img_rgb_norm, axis=0)   # (1, 240, 240, 3)
    pred = _model.predict(inp, verbose=0)         # (1, 1)
    return float(pred[0][0])


def predict_from_bytes(image_bytes: bytes) -> dict:
    if _model is None:
        raise RuntimeError("ML model not loaded — call load_model() at startup")

    bgr = _to_bgr(image_bytes)

    # Four augmentation variants with weighted ensemble
    h, w = bgr.shape[:2]
    M = cv2.getRotationMatrix2D((w // 2, h // 2), 5, 1.0)
    rotated = cv2.warpAffine(bgr, M, (w, h))

    variants = [
        (_preprocess(bgr), 0.40),
        (_preprocess(cv2.resize(bgr, (300, 300))), 0.30),
        (_preprocess(cv2.flip(bgr, 1)), 0.15),
        (_preprocess(rotated), 0.15),
    ]

    weighted = sum(_run(img) * w for img, w in variants)

    # Calibration: push prediction away from the 0.5 boundary
    if weighted > 0.5:
        weighted = min(0.5 + (weighted - 0.5) * 1.2, 1.0)
    else:
        weighted = max(0.5 - (0.5 - weighted) * 1.2, 0.0)

    has_tumor = weighted >= 0.5
    return {
        "prediction": "TUMOR DETECTED" if has_tumor else "NO TUMOR DETECTED",
        "has_tumor": has_tumor,
        "probability": round(weighted, 4),
        "confidence": round(abs(weighted - 0.5) * 200, 1),
    }
