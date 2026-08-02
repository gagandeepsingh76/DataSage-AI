import os
import sys
import json
import pandas as pd

# Add backend directory to sys.path
sys.path.insert(0, os.path.abspath("backend"))
sys.path.insert(0, os.path.abspath("../backend"))

from app.services.profiler import DatasetProfiler
from app.agents.planner import AgentPlanner
from app.tools.pandas_engine import PandasEngine
from app.services.grounding import VerificationEngine, AnswerSynthesizer, VisualizationBuilder

os.makedirs("sample_outputs", exist_ok=True)

csv_path = "sample_data/ecommerce_sales.csv" if os.path.exists("sample_data/ecommerce_sales.csv") else "../sample_data/ecommerce_sales.csv"

with open(csv_path, "rb") as f:
    csv_bytes = f.read()

df, profile = DatasetProfiler.load_and_profile(csv_bytes, "ecommerce_sales.csv")

benchmark_questions = [
    "What is the total revenue and profit across all orders?",
    "Which region generated the most revenue?",
    "What were the top 3 products by profit in the Electronics category?",
    "Compare revenue across customer segments.",
    "What percentage of total revenue comes from Electronics?",
    "Show the trend in monthly revenue over time.",
    "Which month grew fastest in revenue?",
    "What is the distribution of unit prices?",
    "Are there any unusual or outlier transactions in revenue?",
    "Which region generated the highest average profit for Corporate customers?"
]

benchmark_results = []
markdown_summary = "# DataSage AI — Benchmark Analytical Q&A Outputs\n\nExecuted over `sample_data/ecommerce_sales.csv` (150 rows).\n\n"

for idx, q in enumerate(benchmark_questions, 1):
    plan, p_warnings = AgentPlanner.create_plan(q, profile)
    records, evidence, e_warnings = PandasEngine.execute_plan(df, plan)
    all_warnings = p_warnings + e_warnings
    verification = VerificationEngine.verify(plan, evidence, all_warnings)
    answer = AnswerSynthesizer.compose_answer(q, plan, evidence, verification)
    viz = VisualizationBuilder.build_spec(plan, evidence)
    
    res_entry = {
        "id": idx,
        "question": q,
        "answer": answer,
        "verification_status": verification.status.value,
        "confidence_score": verification.confidence_score,
        "plan": plan.dict(),
        "evidence_rows": len(evidence.data),
        "evidence_preview": evidence.data[:3],
        "warnings": all_warnings
    }
    benchmark_results.append(res_entry)
    
    markdown_summary += f"### Question {idx}: {q}\n"
    markdown_summary += f"**Answer**: {answer}\n\n"
    markdown_summary += f"- **Verification Status**: `{verification.status.value}` (Confidence: {verification.confidence_score * 100}%)\n"
    markdown_summary += f"- **Intent**: `{plan.intent.value}` | **Metrics**: `{plan.metrics}` | **Dimensions**: `{plan.dimensions}`\n"
    markdown_summary += f"- **Reasoning Summary**: *{plan.reasoning_summary}*\n\n"
    if evidence.data:
        markdown_summary += f"**Evidence Table (Top Rows)**:\n```json\n" + json.dumps(evidence.data[:3], indent=2) + "\n```\n\n---\n\n"

out_json = "sample_outputs/benchmark_results.json" if os.path.exists("sample_outputs") else "../sample_outputs/benchmark_results.json"
out_md = "sample_outputs/benchmark_summary.md" if os.path.exists("sample_outputs") else "../sample_outputs/benchmark_summary.md"

with open(out_json, "w") as f:
    json.dump(benchmark_results, f, indent=2)

with open(out_md, "w") as f:
    f.write(markdown_summary)

print(f"Successfully generated benchmark outputs for {len(benchmark_questions)} questions in sample_outputs/")
