import math
import re
import pandas as pd
import numpy as np
from typing import Dict, Any, List, Optional, Tuple, Union
from app.schemas.analysis_plan import (
    AnalysisPlan, AnalysisIntent, AggregationType, FilterOperator, FilterSpec, SortOrder
)
from app.schemas.response import EvidenceTable
from app.services.profiler import sanitize_json_val

def parse_numeric_series(series: pd.Series) -> pd.Series:
    """Parses numeric, currency ($1,000.50), or percentage (15.5%) series to clean numeric floats."""
    if pd.api.types.is_numeric_dtype(series):
        return series.astype(float)
    
    cleaned = series.astype(str).str.strip()
    cleaned = cleaned.str.replace(r"[\$,]", "", regex=True)
    cleaned = cleaned.str.replace(r"\%$", "", regex=True)
    return pd.to_numeric(cleaned, errors="coerce")

def apply_filters(df: pd.DataFrame, filters: List[FilterSpec]) -> Tuple[pd.DataFrame, List[str]]:
    filtered_df = df.copy()
    applied_warnings = []

    for f in filters:
        if f.column not in filtered_df.columns:
            applied_warnings.append(f"Filter column '{f.column}' not found in dataset. Filter skipped.")
            continue

        col_series = filtered_df[f.column]
        op = f.operator
        val = f.value

        # Handle numeric conversion if target column looks numeric
        if isinstance(val, (int, float)) and not pd.api.types.is_numeric_dtype(col_series):
            parsed_series = parse_numeric_series(col_series)
            if not parsed_series.isna().all():
                col_series = parsed_series

        try:
            if op == FilterOperator.EQUALS:
                filtered_df = filtered_df[col_series == val]
            elif op == FilterOperator.NOT_EQUALS:
                filtered_df = filtered_df[col_series != val]
            elif op == FilterOperator.GREATER_THAN:
                filtered_df = filtered_df[col_series > float(val)]
            elif op == FilterOperator.GREATER_THAN_OR_EQUAL:
                filtered_df = filtered_df[col_series >= float(val)]
            elif op == FilterOperator.LESS_THAN:
                filtered_df = filtered_df[col_series < float(val)]
            elif op == FilterOperator.LESS_THAN_OR_EQUAL:
                filtered_df = filtered_df[col_series <= float(val)]
            elif op == FilterOperator.CONTAINS:
                filtered_df = filtered_df[col_series.astype(str).str.contains(str(val), case=False, na=False)]
            elif op == FilterOperator.IN:
                val_list = val if isinstance(val, list) else [val]
                filtered_df = filtered_df[col_series.isin(val_list)]
        except Exception as e:
            applied_warnings.append(f"Failed to apply filter '{f.column} {op.value} {val}': {str(e)}")

    return filtered_df, applied_warnings

class PandasEngine:
    @staticmethod
    def execute_plan(df: pd.DataFrame, plan: AnalysisPlan) -> Tuple[List[Dict[str, Any]], EvidenceTable, List[str]]:
        warnings: List[str] = []
        row_count_before = len(df)

        # 1. Filter rows
        working_df, filter_warnings = apply_filters(df, plan.filters)
        warnings.extend(filter_warnings)
        row_count_after = len(working_df)

        if working_df.empty:
            empty_evidence = EvidenceTable(
                columns_used=plan.dimensions + plan.metrics,
                row_count_before_filter=row_count_before,
                row_count_after_filter=0,
                data=[],
                column_types={c: str(df[c].dtype) for c in df.columns if c in plan.dimensions + plan.metrics}
            )
            warnings.append("No rows matched the requested filter conditions.")
            return [], empty_evidence, warnings

        # Pre-process metrics columns to float if needed
        for m in plan.metrics:
            if m in working_df.columns and not pd.api.types.is_numeric_dtype(working_df[m]):
                working_df[m] = parse_numeric_series(working_df[m])

        result_df = pd.DataFrame()

        # 2. Time-series pre-processing
        if plan.time_column and plan.time_column in working_df.columns:
            try:
                working_df[plan.time_column] = pd.to_datetime(working_df[plan.time_column], errors="coerce")
                if plan.time_grain == "month":
                    working_df["period"] = working_df[plan.time_column].dt.to_period("M").astype(str)
                elif plan.time_grain == "quarter":
                    working_df["period"] = working_df[plan.time_column].dt.to_period("Q").astype(str)
                elif plan.time_grain == "year":
                    working_df["period"] = working_df[plan.time_column].dt.to_period("Y").astype(str)
                elif plan.time_grain == "day":
                    working_df["period"] = working_df[plan.time_column].dt.strftime("%Y-%m-%d")
                else:
                    working_df["period"] = working_df[plan.time_column].dt.strftime("%Y-%m-%d")
                
                # Replace time_column in dimensions with "period" if time trend
                if plan.intent in [AnalysisIntent.TIME_TREND, AnalysisIntent.GROWTH_RATE] and "period" not in plan.dimensions:
                    plan.dimensions = ["period"] + [d for d in plan.dimensions if d != plan.time_column]
            except Exception as e:
                warnings.append(f"Failed to parse time column '{plan.time_column}': {str(e)}")

        # 3. Perform analysis according to Intent
        if not plan.dimensions and plan.metrics:
            # Global Aggregation over dataset without dimensions
            agg_dict = {}
            for m in plan.metrics:
                if m in working_df.columns:
                    agg_fn = plan.aggregation.value
                    if agg_fn == "sum":
                        agg_dict[m] = working_df[m].sum()
                    elif agg_fn == "mean":
                        agg_dict[m] = working_df[m].mean()
                    elif agg_fn == "median":
                        agg_dict[m] = working_df[m].median()
                    elif agg_fn == "min":
                        agg_dict[m] = working_df[m].min()
                    elif agg_fn == "max":
                        agg_dict[m] = working_df[m].max()
                    elif agg_fn == "count":
                        agg_dict[m] = working_df[m].count()
                    elif agg_fn == "count_distinct":
                        agg_dict[m] = working_df[m].nunique()
                    elif agg_fn == "std":
                        agg_dict[m] = working_df[m].std()

            result_df = pd.DataFrame([agg_dict])

        elif plan.dimensions:
            valid_dims = [d for d in plan.dimensions if d in working_df.columns]
            valid_metrics = [m for m in plan.metrics if m in working_df.columns]

            if not valid_dims:
                warnings.append("None of the specified dimension columns were found.")
                result_df = pd.DataFrame()
            else:
                if not valid_metrics:
                    # Default count if metric is empty
                    grouped = working_df.groupby(valid_dims, dropna=False).size().reset_index(name="count")
                    result_df = grouped
                    plan.metrics = ["count"]
                else:
                    agg_map = {}
                    for m in valid_metrics:
                        agg_fn = plan.aggregation.value
                        if agg_fn == "count_distinct":
                            agg_map[m] = "nunique"
                        else:
                            agg_map[m] = agg_fn
                    
                    result_df = working_df.groupby(valid_dims, dropna=False).agg(agg_map).reset_index()

        # 4. Secondary metric calculations (e.g. share %, growth rate)
        if not result_df.empty:
            # Percentage Share
            if plan.intent == AnalysisIntent.PERCENTAGE_SHARE or "share" in plan.secondary_metrics:
                for m in plan.metrics:
                    if m in result_df.columns and pd.api.types.is_numeric_dtype(result_df[m]):
                        total_val = result_df[m].sum()
                        if total_val != 0:
                            result_df[f"{m}_share_pct"] = (result_df[m] / total_val * 100).round(2)

            # Growth rate / Period over period change
            if (plan.intent == AnalysisIntent.GROWTH_RATE or "growth" in plan.secondary_metrics) and len(result_df) > 1:
                for m in plan.metrics:
                    if m in result_df.columns and pd.api.types.is_numeric_dtype(result_df[m]):
                        result_df[f"{m}_change"] = result_df[m].diff()
                        result_df[f"{m}_growth_pct"] = (result_df[m].pct_change() * 100).round(2)

            # Outlier detection
            if plan.intent == AnalysisIntent.OUTLIER_DETECTION and plan.metrics:
                m = plan.metrics[0]
                if m in working_df.columns and pd.api.types.is_numeric_dtype(working_df[m]):
                    q1 = working_df[m].quantile(0.25)
                    q3 = working_df[m].quantile(0.75)
                    iqr = q3 - q1
                    lower_bound = q1 - 1.5 * iqr
                    upper_bound = q3 + 1.5 * iqr
                    outliers_df = working_df[(working_df[m] < lower_bound) | (working_df[m] > upper_bound)]
                    result_df = outliers_df

        # 5. Sorting & Limit
        if not result_df.empty and plan.sort != SortOrder.NONE and plan.metrics:
            sort_col = plan.metrics[0]
            if sort_col in result_df.columns:
                ascending = (plan.sort == SortOrder.ASCENDING)
                result_df = result_df.sort_values(by=sort_col, ascending=ascending)

        if not result_df.empty and plan.limit and plan.limit > 0:
            result_df = result_df.head(plan.limit)

        # Build clean JSON dict results
        records = []
        if not result_df.empty:
            for row in result_df.to_dict(orient="records"):
                records.append({str(k): sanitize_json_val(v) for k, v in row.items()})

        columns_used = list(set([c for c in plan.dimensions + plan.metrics if c in df.columns]))
        col_types = {c: str(df[c].dtype) for c in columns_used}

        evidence = EvidenceTable(
            columns_used=columns_used,
            row_count_before_filter=row_count_before,
            row_count_after_filter=row_count_after,
            data=records,
            column_types=col_types
        )

        return records, evidence, warnings
