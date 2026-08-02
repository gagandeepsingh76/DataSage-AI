import pandas as pd
from app.services.profiler import DatasetProfiler

def test_profiler_csv_parsing():
    csv_data = b"order_id,date,region,revenue,units\n1,2026-01-01,North,100.5,5\n2,2026-01-02,South,200.0,10\n3,2026-01-03,North,150.0,8\n"
    df, profile = DatasetProfiler.load_and_profile(csv_data, "test.csv")

    assert len(df) == 3
    assert profile.row_count == 3
    assert profile.column_count == 5
    assert profile.duplicated_row_count == 0

    col_names = [c.name for c in profile.columns]
    assert "region" in col_names
    assert "revenue" in col_names

    # Check semantic categories
    sem_map = {c.name: c.semantic_category for c in profile.columns}
    assert sem_map["revenue"] == "currency"
    assert sem_map["date"] == "datetime"
    assert sem_map["region"] == "categorical"

def test_profiler_missing_values():
    csv_data = b"product,price\nWidget A,10.0\nWidget B,\nWidget C,\nWidget D,\n"
    df, profile = DatasetProfiler.load_and_profile(csv_data, "missing.csv")

    price_col = next(c for c in profile.columns if c.name == "price")
    assert price_col.missing_count == 3
    assert price_col.missing_percentage == 75.0

    # Ensure quality insight flagged high missing values
    insights = [q.issue_type for q in profile.quality_insights]
    assert "high_missing_values" in insights
