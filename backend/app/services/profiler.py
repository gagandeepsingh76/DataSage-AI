import io
import re
import math
import pandas as pd
import numpy as np
from typing import Tuple, List, Dict, Any, Optional
from app.schemas.profile import ColumnProfile, DataQualityInsight, DatasetOverview

def normalize_column_name(col: str) -> str:
    # Lowercase, replace non-alphanumeric chars with underscore, strip extra underscores
    clean = re.sub(r"[^a-zA-Z0-9]", "_", col.lower().strip())
    clean = re.sub(r"_+", "_", clean).strip("_")
    return clean or "column"

def infer_semantic_category(col_name: str, series: pd.Series, dtype_str: str) -> str:
    norm_name = normalize_column_name(col_name)
    non_null_count = series.dropna().count()
    unique_count = series.nunique()

    # 1. Identifier
    if ("id" in norm_name or "code" in norm_name or "sku" in norm_name or "number" in norm_name) and unique_count > 0.8 * non_null_count:
        return "identifier"

    # 2. Datetime
    if "date" in norm_name or "time" in norm_name or "year" in norm_name or "month" in norm_name or "day" in norm_name:
        return "datetime"
    if pd.api.types.is_datetime64_any_dtype(series):
        return "datetime"

    # Try parsing string to date if object type
    if dtype_str == "object" and non_null_count > 0:
        sample_str = str(series.dropna().iloc[0]) if not series.dropna().empty else ""
        if re.search(r"^\d{4}[-/]\d{1,2}[-/]\d{1,2}", sample_str) or re.search(r"^\d{1,2}[-/]\d{1,2}[-/]\d{4}", sample_str):
            return "datetime"

    # 3. Numeric / Currency / Percentage
    if pd.api.types.is_numeric_dtype(series):
        if any(keyword in norm_name for keyword in ["price", "cost", "revenue", "profit", "sales", "amount", "salary", "usd", "euro", "discount"]):
            return "currency"
        if any(keyword in norm_name for keyword in ["rate", "percent", "pct", "share", "margin", "growth", "ratio"]):
            return "percentage"
        return "numeric"

    # String numerics (currency / percentage formatted as strings e.g. "$1,200.50" or "15.5%")
    if dtype_str == "object" and non_null_count > 0:
        sample_vals = series.dropna().astype(str).head(10)
        if sample_vals.str.contains(r"^\$\s*[\d,]+(\.\d+)?$").all():
            return "currency"
        if sample_vals.str.contains(r"^[\d\.]+\s*\%$").all():
            return "percentage"

    # 4. Boolean
    if pd.api.types.is_bool_dtype(series) or (unique_count == 2 and set(series.dropna().unique()).issubset({True, False, 1, 0, "Yes", "No", "yes", "no", "Y", "N", "true", "false"})):
        return "boolean"

    # 5. Categorical vs Free Text
    if unique_count <= 100 or (non_null_count > 0 and (unique_count / non_null_count) < 0.3):
        return "categorical"

    return "free_text"

def sanitize_json_val(val: Any) -> Any:
    if val is None or pd.isna(val):
        return None
    if isinstance(val, (np.integer, int)):
        return int(val)
    if isinstance(val, (np.floating, float)):
        if math.isnan(val) or math.isinf(val):
            return None
        return float(val)
    if isinstance(val, (pd.Timestamp, np.datetime64)):
        return str(val)
    return str(val)

class DatasetProfiler:
    @staticmethod
    def profile_dataframe(filename: str, file_size_bytes: int, df: pd.DataFrame) -> DatasetOverview:
        total_rows = len(df)
        total_cols = len(df.columns)
        dup_rows = int(df.duplicated().sum())

        column_profiles: List[ColumnProfile] = []
        quality_insights: List[DataQualityInsight] = []

        # Check duplicate rows
        if dup_rows > 0:
            quality_insights.append(DataQualityInsight(
                severity="warning",
                issue_type="duplicate_rows",
                description=f"Dataset contains {dup_rows} duplicated rows ({round(dup_rows / max(total_rows, 1) * 100, 1)}%).",
                recommendation="Consider deduplicating rows if each entry is expected to be unique."
            ))

        for col in df.columns:
            series = df[col]
            norm_name = normalize_column_name(str(col))
            dtype_str = str(series.dtype)
            sem_cat = infer_semantic_category(str(col), series, dtype_str)
            missing_count = int(series.isna().sum())
            missing_pct = float(round((missing_count / max(total_rows, 1)) * 100, 2))
            unique_cnt = int(series.nunique(dropna=True))

            # Sample values
            sample_vals = [sanitize_json_val(v) for v in series.dropna().head(5).tolist()]

            # Stats for numeric / currency / percentage / datetime
            min_val = max_val = mean_val = median_val = std_val = None
            if pd.api.types.is_numeric_dtype(series) and not series.dropna().empty:
                min_val = sanitize_json_val(series.min())
                max_val = sanitize_json_val(series.max())
                mean_val = float(round(series.mean(), 4)) if not pd.isna(series.mean()) else None
                median_val = float(round(series.median(), 4)) if not pd.isna(series.median()) else None
                std_val = float(round(series.std(), 4)) if not pd.isna(series.std()) else None

            # Quality insights per column
            if missing_pct > 30.0:
                quality_insights.append(DataQualityInsight(
                    severity="warning" if missing_pct < 60.0 else "critical",
                    column=str(col),
                    issue_type="high_missing_values",
                    description=f"Column '{col}' is missing {missing_pct}% of its values ({missing_count}/{total_rows}).",
                    recommendation="Filter out missing rows or impute values before aggregations."
                ))

            if unique_cnt == 1 and total_rows > 1:
                quality_insights.append(DataQualityInsight(
                    severity="info",
                    column=str(col),
                    issue_type="constant_column",
                    description=f"Column '{col}' has a constant value across all rows.",
                    recommendation="Constant columns provide no variance for comparison queries."
                ))

            if dtype_str == "object" and sem_cat in ["currency", "percentage"]:
                quality_insights.append(DataQualityInsight(
                    severity="info",
                    column=str(col),
                    issue_type="formatted_string_numeric",
                    description=f"Column '{col}' contains formatted numeric strings ({sem_cat}).",
                    recommendation="Will automatically parse currency/percentage symbols to numbers during analysis."
                ))

            profile = ColumnProfile(
                name=str(col),
                normalized_name=norm_name,
                dtype=dtype_str,
                semantic_category=sem_cat,
                sample_values=sample_vals,
                missing_count=missing_count,
                missing_percentage=missing_pct,
                unique_count=unique_cnt,
                min_val=min_val,
                max_val=max_val,
                mean_val=mean_val,
                median_val=median_val,
                std_val=std_val
            )
            column_profiles.append(profile)

        # Preview rows (first 10)
        preview_data = []
        for record in df.head(10).to_dict(orient="records"):
            preview_data.append({k: sanitize_json_val(v) for k, v in record.items()})

        return DatasetOverview(
            dataset_id="",
            filename=filename,
            file_size_bytes=file_size_bytes,
            row_count=total_rows,
            column_count=total_cols,
            duplicated_row_count=dup_rows,
            columns=column_profiles,
            quality_insights=quality_insights,
            preview_rows=preview_data
        )

    @staticmethod
    def load_and_profile(file_bytes: bytes, filename: str) -> Tuple[pd.DataFrame, DatasetOverview]:
        ext = str(filename.split(".")[-1]).lower()
        
        try:
            if ext == "csv":
                # Try UTF-8 first, fallback to latin-1
                try:
                    df = pd.read_csv(io.BytesIO(file_bytes), encoding="utf-8")
                except UnicodeDecodeError:
                    df = pd.read_csv(io.BytesIO(file_bytes), encoding="latin-1")
            elif ext in ["xlsx", "xls"]:
                df = pd.read_excel(io.BytesIO(file_bytes), engine="openpyxl")
            else:
                raise ValueError(f"Unsupported file format: {ext}")
        except Exception as e:
            raise ValueError(f"Failed to parse file '{filename}': {str(e)}")

        if df.empty:
            raise ValueError(f"The uploaded dataset '{filename}' is empty (0 rows).")

        # Fix duplicate column names by appending _1, _2
        cols = list(df.columns)
        seen = {}
        new_cols = []
        for c in cols:
            c_str = str(c).strip() if pd.notna(c) else "unnamed"
            if c_str in seen:
                seen[c_str] += 1
                new_cols.append(f"{c_str}_{seen[c_str]}")
            else:
                seen[c_str] = 0
                new_cols.append(c_str)
        df.columns = new_cols

        profile = DatasetProfiler.profile_dataframe(filename, len(file_bytes), df)
        return df, profile
