from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field
from app.schemas.analysis_plan import AnalysisPlan, VisualizationType
from app.schemas.verification import VerificationResult

class EvidenceTable(BaseModel):
    columns_used: List[str]
    row_count_before_filter: int
    row_count_after_filter: int
    data: List[Dict[str, Any]]
    column_types: Dict[str, str]

class VisualizationSeries(BaseModel):
    name: str
    data_key: str

class VisualizationSpec(BaseModel):
    type: VisualizationType
    title: str
    x_axis_key: Optional[str] = None
    y_axis_keys: List[str] = Field(default_factory=list)
    series: List[VisualizationSeries] = Field(default_factory=list)
    data: List[Dict[str, Any]] = Field(default_factory=list)

class QueryResponse(BaseModel):
    question: str
    answer: str
    analysis_plan: AnalysisPlan
    verification: VerificationResult
    evidence: EvidenceTable
    visualization: Optional[VisualizationSpec] = None
    warnings: List[str] = Field(default_factory=list)
    execution_time_ms: float
