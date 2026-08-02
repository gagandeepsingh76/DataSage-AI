from typing import List, Optional
from enum import Enum
from pydantic import BaseModel, Field

class VerificationStatus(str, Enum):
    VERIFIED = "VERIFIED"
    PARTIALLY_VERIFIED = "PARTIALLY_VERIFIED"
    INSUFFICIENT_DATA = "INSUFFICIENT_DATA"
    INVALID_QUESTION = "INVALID_QUESTION"

class VerificationCheck(BaseModel):
    check_name: str
    passed: bool
    details: str

class VerificationResult(BaseModel):
    status: VerificationStatus
    is_valid: bool
    checks: List[VerificationCheck] = Field(default_factory=list)
    confidence_score: float = Field(default=1.0, ge=0.0, le=1.0)
    notes: List[str] = Field(default_factory=list)
