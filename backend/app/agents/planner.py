import json
import re
from typing import Dict, Any, List, Optional, Tuple
from app.schemas.analysis_plan import AnalysisPlan, FilterSpec, AggregationType
from app.schemas.profile import DatasetOverview
from app.agents.providers import get_llm_provider, HeuristicPlannerProvider

def repair_plan_columns(plan: AnalysisPlan, profile: DatasetOverview) -> Tuple[AnalysisPlan, List[str]]:
    warnings = []
    dataset_cols = {col.name: col for col in profile.columns}
    dataset_cols_lower = {col.name.lower(): col.name for col in profile.columns}

    # Repair Metrics
    repaired_metrics = []
    for m in plan.metrics:
        if m in dataset_cols:
            repaired_metrics.append(m)
        elif m.lower() in dataset_cols_lower:
            repaired_metrics.append(dataset_cols_lower[m.lower()])
        else:
            # Try fuzzy match
            matched = False
            for col_name in dataset_cols.keys():
                if m.lower() in col_name.lower() or col_name.lower() in m.lower():
                    repaired_metrics.append(col_name)
                    warnings.append(f"Mapped metric column '{m}' to '{col_name}'.")
                    matched = True
                    break
            if not matched:
                warnings.append(f"Requested metric column '{m}' does not exist in dataset.")

    if not repaired_metrics:
        # Fallback to first numeric column
        numeric_cols = [c.name for c in profile.columns if c.semantic_category in ["numeric", "currency", "percentage"]]
        if numeric_cols:
            repaired_metrics = [numeric_cols[0]]
            warnings.append(f"Fallback metric selected: '{numeric_cols[0]}'.")

    # Repair Dimensions
    repaired_dims = []
    for d in plan.dimensions:
        if d in dataset_cols:
            repaired_dims.append(d)
        elif d.lower() in dataset_cols_lower:
            repaired_dims.append(dataset_cols_lower[d.lower()])
        else:
            # Try fuzzy match
            matched = False
            for col_name in dataset_cols.keys():
                if d.lower() in col_name.lower() or col_name.lower() in d.lower():
                    repaired_dims.append(col_name)
                    warnings.append(f"Mapped dimension column '{d}' to '{col_name}'.")
                    matched = True
                    break
            if not matched:
                warnings.append(f"Requested dimension column '{d}' does not exist in dataset.")

    # Repair Filters
    repaired_filters = []
    for f in plan.filters:
        col = f.column
        if col in dataset_cols:
            repaired_filters.append(f)
        elif col.lower() in dataset_cols_lower:
            f.column = dataset_cols_lower[col.lower()]
            repaired_filters.append(f)
        else:
            warnings.append(f"Filter column '{col}' not found in dataset. Filter omitted.")

    plan.metrics = repaired_metrics
    plan.dimensions = repaired_dims
    plan.filters = repaired_filters

    return plan, warnings

class AgentPlanner:
    @staticmethod
    def create_plan(question: str, profile: DatasetOverview, conversation_history: Optional[List[Dict[str, str]]] = None) -> Tuple[AnalysisPlan, List[str]]:
        provider = get_llm_provider()
        raw_json = ""
        warnings = []

        try:
            raw_json = provider.generate_analysis_plan_json(question, profile, conversation_history)
            # Remove any trailing codeblock markers if any
            clean_json = raw_json.strip()
            clean_json = re.sub(r"^```json\s*", "", clean_json)
            clean_json = re.sub(r"^```\s*", "", clean_json)
            clean_json = re.sub(r"\s*```$", "", clean_json)
            
            plan_dict = json.loads(clean_json)
            plan = AnalysisPlan(**plan_dict)
        except Exception as e:
            warnings.append(f"AI Provider plan generation error: {str(e)}. Falling back to deterministic planner.")
            fallback = HeuristicPlannerProvider()
            raw_json = fallback.generate_analysis_plan_json(question, profile, conversation_history)
            plan_dict = json.loads(raw_json)
            plan = AnalysisPlan(**plan_dict)

        validated_plan, repair_warnings = repair_plan_columns(plan, profile)
        warnings.extend(repair_warnings)

        return validated_plan, warnings
