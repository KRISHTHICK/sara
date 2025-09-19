from pydantic import BaseModel

class FaultReport(BaseModel):
    probable_cause: str
    verify_steps: list
    corrective_actions: list
    confidence: float
