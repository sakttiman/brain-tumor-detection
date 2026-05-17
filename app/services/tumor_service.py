import base64
from app.ml.predict import predict_from_bytes
from app.ml.display import DisplayTumor


async def analyze_image(image_bytes: bytes, filename: str) -> dict:
    """Run prediction + tumor annotation, return combined result dict."""
    result = predict_from_bytes(image_bytes)

    dt = DisplayTumor()
    dt.read_image(image_bytes)
    annotated_b64 = dt.get_annotated_base64()

    original_b64 = base64.b64encode(image_bytes).decode("utf-8")

    return {
        **result,
        "original_image": original_b64,
        "annotated_image": annotated_b64,
        "image_filename": filename,
    }
