from typing import Any, Dict, Optional
from pydantic import BaseModel

class ForecastRequest(BaseModel):
    horizon_days: int
    budget_modifiers: Dict[str, float]
    job_id: Optional[str] = None


class InterpretRequest(BaseModel):
    payload: Dict[str, Any]
