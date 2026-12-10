
from pydantic import BaseModel
from typing import List

class Prediction(BaseModel):
    class_id: int
    label: str
    confidence: float

class ClassificationResponse(BaseModel):
    filename: str
    model: str
    predictions: List[Prediction]
