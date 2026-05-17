from pydantic import BaseModel
from typing import Optional


class TestResultOut(BaseModel):
    id: str
    patient_id: str
    doctor_id: str
    prediction: str
    has_tumor: bool
    probability: float
    confidence: float
    image_filename: str
    original_image: Optional[str] = None
    annotated_image: Optional[str] = None
    created_at: str
