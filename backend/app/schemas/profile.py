from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field

class ColumnProfile(BaseModel):
    name: str
    normalized_name: str
    dtype: str
    semantic_category: str  # identifier, numeric, categorical, datetime, boolean, currency, percentage, free_text, unknown
    sample_values: List[Any]
    missing_count: int
    missing_percentage: float
    unique_count: int
    min_val: Optional[Any] = None
    max_val: Optional[Any] = None
    mean_val: Optional[float] = None
    median_val: Optional[float] = None
    std_val: Optional[float] = None

class DataQualityInsight(BaseModel):
    severity: str  # info, warning, critical
    column: Optional[str] = None
    issue_type: str
    description: str
    recommendation: str

class DatasetOverview(BaseModel):
    dataset_id: str
    filename: str
    file_size_bytes: int
    row_count: int
    column_count: int
    duplicated_row_count: int
    columns: List[ColumnProfile]
    quality_insights: List[DataQualityInsight]
    preview_rows: List[Dict[str, Any]]
