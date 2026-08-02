import pandas as pd
from app.services.profiler import DatasetProfiler
from app.agents.planner import AgentPlanner

def test_heuristic_planner():
    csv_data = b"region,category,revenue,profit\nNorth,Tech,1000,200\nSouth,Fashion,500,50\n"
    df, profile = DatasetProfiler.load_and_profile(csv_data, "test.csv")

    question = "Which region generated the highest revenue?"
    plan, warnings = AgentPlanner.create_plan(question, profile)

    assert plan.metrics == ["revenue"]
    assert "region" in plan.dimensions
    assert plan.intent.value in ["ranking", "group_comparison"]
    assert plan.sort.value == "descending"

def test_planner_column_repair():
    csv_data = b"total_sales,user_segment\n100,Consumer\n200,Corporate\n"
    df, profile = DatasetProfiler.load_and_profile(csv_data, "test.csv")

    # Ask with fuzzy/alternate name "sales" instead of "total_sales"
    question = "What is the average sales by segment?"
    plan, warnings = AgentPlanner.create_plan(question, profile)

    assert "total_sales" in plan.metrics
