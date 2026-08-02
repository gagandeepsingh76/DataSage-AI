from typing import List, Dict, Any, Optional, Union
from enum import Enum
from pydantic import BaseModel, Field

class AnalysisIntent(str, Enum):
    SIMPLE_AGGREGATION = "simple_aggregation"
    RANKING = "ranking"
    FILTERING = "filtering"
    GROUP_COMPARISON = "group_comparison"
    PERCENTAGE_SHARE = "percentage_share"
    TIME_TREND = "time_trend"
    GROWTH_RATE = "growth_rate"
    DISTRIBUTION = "distribution"
    OUTLIER_DETECTION = "outlier_detection"
    MULTI_STEP = "multi_step"
    UNKNOWN = "unknown"

class AggregationType(str, Enum):
    SUM = "sum"
    MEAN = "mean"
    MEDIAN = "median"
    COUNT = "count"
    COUNT_DISTINCT = "count_distinct"
    MIN = "min"
    MAX = "max"
    STD = "std"

class SortOrder(str, Enum):
    ASCENDING = "ascending"
    DESCENDING = "descending"
    NONE = "none"

class FilterOperator(str, Enum):
    EQUALS = "=="
    NOT_EQUALS = "!="
    GREATER_THAN = ">"
    GREATER_THAN_OR_EQUAL = ">="
    LESS_THAN = "<"
    LESS_THAN_OR_EQUAL = "<="
    CONTAINS = "contains"
    IN = "in"

class FilterSpec(BaseModel):
    column: str
    operator: FilterOperator
    value: Union[str, int, float, List[Any]]

class VisualizationType(str, Enum):
    BAR = "bar"
    LINE = "line"
    SCATTER = "scatter"
    HISTOGRAM = "histogram"
    PIE = "pie"
    NONE = "none"

class AnalysisPlan(BaseModel):
    intent: AnalysisIntent = Field(..., description="Primary analytical intent")
    metrics: List[str] = Field(default_factory=list, description="Target numeric column(s) for computation")
    dimensions: List[str] = Field(default_factory=list, description="Categorical or date column(s) to group by")
    filters: List[FilterSpec] = Field(default_factory=list, description="Filter conditions to apply prior to aggregation")
    aggregation: AggregationType = Field(default=AggregationType.SUM, description="Aggregation function")
    sort: SortOrder = Field(default=SortOrder.DESCENDING, description="Sort order of final output")
    limit: Optional[int] = Field(default=None, description="Maximum number of rows/records to return (e.g. top N)")
    time_column: Optional[str] = Field(default=None, description="Time/date column for temporal analysis")
    time_grain: Optional[str] = Field(default=None, description="Temporal grain: 'day', 'month', 'quarter', 'year'")
    secondary_metrics: List[str] = Field(default_factory=list, description="Secondary calculated metrics e.g. growth, share")
    visualization: VisualizationType = Field(default=VisualizationType.NONE, description="Recommended chart type")
    reasoning_summary: str = Field(..., description="Clear breakdown of why this computation plan was chosen")
