import pandas as pd
from app.schemas.analysis_plan import AnalysisPlan, AnalysisIntent, AggregationType, FilterSpec, FilterOperator, SortOrder
from app.tools.pandas_engine import PandasEngine

def test_pandas_engine_ranking():
    df = pd.DataFrame({
        "region": ["North", "South", "East", "West", "North"],
        "revenue": [1000.0, 500.0, 750.0, 1200.0, 300.0]
    })

    plan = AnalysisPlan(
        intent=AnalysisIntent.RANKING,
        metrics=["revenue"],
        dimensions=["region"],
        aggregation=AggregationType.SUM,
        sort=SortOrder.DESCENDING,
        limit=2,
        reasoning_summary="Rank top regions by total revenue"
    )

    records, evidence, warnings = PandasEngine.execute_plan(df, plan)

    assert len(records) == 2
    assert records[0]["region"] == "North"  # 1000 + 300 = 1300
    assert records[0]["revenue"] == 1300.0
    assert records[1]["region"] == "West"   # 1200.0
    assert records[1]["revenue"] == 1200.0

def test_pandas_engine_filtering():
    df = pd.DataFrame({
        "category": ["Electronics", "Clothing", "Electronics", "Books"],
        "profit": [100, 50, 200, 30]
    })

    plan = AnalysisPlan(
        intent=AnalysisIntent.SIMPLE_AGGREGATION,
        metrics=["profit"],
        dimensions=["category"],
        filters=[FilterSpec(column="category", operator=FilterOperator.EQUALS, value="Electronics")],
        aggregation=AggregationType.SUM,
        reasoning_summary="Total profit for Electronics"
    )

    records, evidence, warnings = PandasEngine.execute_plan(df, plan)

    assert len(records) == 1
    assert records[0]["category"] == "Electronics"
    assert records[0]["profit"] == 300.0
    assert evidence.row_count_after_filter == 2
