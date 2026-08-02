export type SemanticCategory =
  | 'identifier'
  | 'numeric'
  | 'categorical'
  | 'datetime'
  | 'boolean'
  | 'currency'
  | 'percentage'
  | 'free_text'
  | 'unknown';

export interface ColumnProfile {
  name: string;
  normalized_name: string;
  dtype: string;
  semantic_category: SemanticCategory;
  sample_values: (string | number | boolean | null)[];
  missing_count: number;
  missing_percentage: number;
  unique_count: number;
  min_val?: number | string | null;
  max_val?: number | string | null;
  mean_val?: number | null;
  median_val?: number | null;
  std_val?: number | null;
}

export interface DataQualityInsight {
  severity: 'info' | 'warning' | 'critical';
  column?: string | null;
  issue_type: string;
  description: string;
  recommendation: string;
}

export interface DatasetOverview {
  dataset_id: string;
  filename: string;
  file_size_bytes: number;
  row_count: number;
  column_count: number;
  duplicated_row_count: number;
  columns: ColumnProfile[];
  quality_insights: DataQualityInsight[];
  preview_rows: Record<string, any>[];
}

export type AnalysisIntent =
  | 'simple_aggregation'
  | 'ranking'
  | 'filtering'
  | 'group_comparison'
  | 'percentage_share'
  | 'time_trend'
  | 'growth_rate'
  | 'distribution'
  | 'outlier_detection'
  | 'multi_step'
  | 'unknown';

export type AggregationType = 'sum' | 'mean' | 'median' | 'count' | 'count_distinct' | 'min' | 'max' | 'std';

export type SortOrder = 'ascending' | 'descending' | 'none';

export type FilterOperator = '==' | '!=' | '>' | '>=' | '<' | '<=' | 'contains' | 'in';

export interface FilterSpec {
  column: string;
  operator: FilterOperator;
  value: string | number | boolean | (string | number)[];
}

export type VisualizationType = 'bar' | 'line' | 'scatter' | 'histogram' | 'pie' | 'none';

export interface AnalysisPlan {
  intent: AnalysisIntent;
  metrics: string[];
  dimensions: string[];
  filters: FilterSpec[];
  aggregation: AggregationType;
  sort: SortOrder;
  limit?: number | null;
  time_column?: string | null;
  time_grain?: string | null;
  secondary_metrics: string[];
  visualization: VisualizationType;
  reasoning_summary: string;
}

export type VerificationStatus = 'VERIFIED' | 'PARTIALLY_VERIFIED' | 'INSUFFICIENT_DATA' | 'INVALID_QUESTION';

export interface VerificationCheck {
  check_name: string;
  passed: boolean;
  details: string;
}

export interface VerificationResult {
  status: VerificationStatus;
  is_valid: boolean;
  checks: VerificationCheck[];
  confidence_score: number;
  notes: string[];
}

export interface EvidenceTable {
  columns_used: string[];
  row_count_before_filter: number;
  row_count_after_filter: number;
  data: Record<string, any>[];
  column_types: Record<string, string>;
}

export interface VisualizationSeries {
  name: string;
  data_key: string;
}

export interface VisualizationSpec {
  type: VisualizationType;
  title: string;
  x_axis_key?: string | null;
  y_axis_keys: string[];
  series: VisualizationSeries[];
  data: Record<string, any>[];
}

export interface QueryResponse {
  question: string;
  answer: string;
  analysis_plan: AnalysisPlan;
  verification: VerificationResult;
  evidence: EvidenceTable;
  visualization?: VisualizationSpec | null;
  warnings: string[];
  execution_time_ms: number;
}
