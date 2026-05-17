"""
Headless adaptation of displayTumor.py.
No cv2.imshow(); returns base64-encoded annotated image instead.
"""
import base64
import cv2
import numpy as np
from PIL import Image
from io import BytesIO


class DisplayTumor:
    def __init__(self):
        self._org: np.ndarray | None = None

    def read_image(self, image_bytes: bytes):
        pil = Image.open(BytesIO(image_bytes)).convert("RGB")
        self._org = cv2.cvtColor(np.array(pil), cv2.COLOR_RGB2BGR)

    def get_annotated_base64(self) -> str:
        """Find tumor region, draw annotations, return base64 JPEG."""
        if self._org is None:
            raise ValueError("Call read_image() first")

        annotated = self._annotate(self._org.copy())
        _, buf = cv2.imencode(".jpg", annotated, [cv2.IMWRITE_JPEG_QUALITY, 90])
        return base64.b64encode(buf).decode("utf-8")

    def _annotate(self, img: np.ndarray) -> np.ndarray:
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        blurred = cv2.GaussianBlur(gray, (5, 5), 0)
        _, thresh = cv2.threshold(blurred, 45, 255, cv2.THRESH_BINARY)

        kernel = np.ones((5, 5), np.uint8)
        thresh = cv2.erode(thresh, kernel, iterations=2)
        thresh = cv2.dilate(thresh, kernel, iterations=2)

        contours, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        if not contours:
            return img

        largest = max(contours, key=cv2.contourArea)
        if cv2.contourArea(largest) < 100:
            return img

        x, y, w, h = cv2.boundingRect(largest)
        cx, cy = x + w // 2, y + h // 2

        cv2.rectangle(img, (x, y), (x + w, y + h), (0, 255, 0), 2)
        cv2.circle(img, (cx, cy), 6, (0, 0, 255), -1)
        cv2.drawContours(img, [largest], -1, (255, 100, 0), 2)
        cv2.putText(img, "Tumor Region", (x, max(y - 10, 10)),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2)
        return img
