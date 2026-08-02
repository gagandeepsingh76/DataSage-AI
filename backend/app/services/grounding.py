import math
from typing import List, Dict, Any, Optional, Tuple
from app.schemas.analysis_plan import AnalysisPlan, VisualizationType, SortOrder, AnalysisIntent
from app.schemas.verification import VerificationStatus, VerificationCheck, VerificationResult
from app.schemas.response import EvidenceTable, VisualizationSpec, VisualizationSeries

class VerificationEngine:
    @staticmethod
    def verify(plan: AnalysisPlan, evidence: EvidenceTable, warnings: List[str]) -> VerificationResult:
        checks: List[VerificationCheck] = []
        notes: List[str] = []

        # Check 1: Non-empty result
        has_data = len(evidence.data) > 0
        checks.append(VerificationCheck(
            check_name="Non-Empty Computation Output",
            passed=has_data,
            details=f"Returned {len(evidence.data)} rows." if has_data else "Filter or aggregation yielded 0 rows."
        ))

        # Check 2: Data presence after filter
        filter_passed = evidence.row_count_after_filter > 0
        checks.append(VerificationCheck(
            check_name="Filter Non-Zero Row Match",
            passed=filter_passed,
            details=f"Filtered dataset from {evidence.row_count_before_filter} to {evidence.row_count_after_filter} rows."
        ))

        # Check 3: Numeric Finiteness (no NaN/Inf)
        finite_passed = True
        nan_cols = []
        for row in evidence.data:
            for k, v in row.items():
                if isinstance(v, float) and (math.isnan(v) or math.isinf(v)):
                    finite_passed = False
                    nan_cols.append(k)

        checks.append(VerificationCheck(
            check_name="Numeric Finiteness & Sanity",
            passed=finite_passed,
            details="All computed numeric values are finite numbers." if finite_passed else f"Found non-finite (NaN/Inf) values in: {set(nan_cols)}"
        ))

        # Check 4: Columns used exist
        cols_passed = len(evidence.columns_used) > 0
        checks.append(VerificationCheck(
            check_name="Schema Column Grounding",
            passed=cols_passed,
            details=f"Executed over target columns: {', '.join(evidence.columns_used)}."
        ))

        # Check 5: Logical percentage share bounds (0-100%)
        share_cols = [k for k in (evidence.data[0].keys() if evidence.data else []) if "share_pct" in k or "growth_pct" in k]
        pct_bounded = True
        if share_cols:
            for row in evidence.data:
                for col in share_cols:
                    val = row.get(col)
                    if "share_pct" in col and val is not None and (val < 0 or val > 100.01):
                        pct_bounded = False
        if share_cols:
            checks.append(VerificationCheck(
                check_name="Percentage Logical Boundary (0-100%)",
                passed=pct_bounded,
                details="All percentage shares fall within 0% to 100% boundary." if pct_bounded else "Calculated share value fell outside 0-100% boundary."
            ))

        # Determine overall verification status
        passed_count = sum(1 for c in checks if c.passed)
        total_count = len(checks)
        confidence = round(passed_count / max(total_count, 1), 2)

        if not filter_passed or not has_data:
            if "No rows matched" in " ".join(warnings) or "not found" in " ".join(warnings):
                status = VerificationStatus.INSUFFICIENT_DATA
            else:
                status = VerificationStatus.INVALID_QUESTION
        elif passed_count == total_count:
            status = VerificationStatus.VERIFIED
        elif passed_count >= total_count - 1:
            status = VerificationStatus.PARTIALLY_VERIFIED
        else:
            status = VerificationStatus.INSUFFICIENT_DATA

        return VerificationResult(
            status=status,
            is_valid=(status in [VerificationStatus.VERIFIED, VerificationStatus.PARTIALLY_VERIFIED]),
            checks=checks,
            confidence_score=confidence,
            notes=notes
        )

class AnswerSynthesizer:
    @staticmethod
    def compose_answer(question: str, plan: AnalysisPlan, evidence: EvidenceTable, verification: VerificationResult) -> str:
        if not evidence.data:
            return f"No matching data was found to answer '{question}'. Filter conditions excluded all rows in the dataset."

        first_row = evidence.data[0]
        data_count = len(evidence.data)

        # Single record aggregate answer
        if len(evidence.data) == 1 and not plan.dimensions:
            metrics_str = ", ".join([f"{m}: **{first_row.get(m, 'N/A')}**" for m in plan.metrics])
            return f"Based on deterministic calculation across {evidence.row_count_after_filter} rows, the overall {plan.aggregation.value} is {metrics_str}."

        # Ranking answer
        if plan.intent == AnalysisIntent.RANKING and plan.dimensions and plan.metrics:
            dim = plan.dimensions[0]
            metric = plan.metrics[0]
            top_item = first_row.get(dim, "Unknown")
            top_val = first_row.get(metric, "N/A")
            sort_label = "fastest/highest" if plan.sort == SortOrder.DESCENDING else "lowest/slowest"
            
            if data_count > 1:
                runner_up = evidence.data[1].get(dim, "Unknown")
                runner_val = evidence.data[1].get(metric, "N/A")
                return f"**{top_item}** ranked {sort_label} with a total {metric} of **{top_val}**, followed by **{runner_up}** (**{runner_val}**)."
            return f"**{top_item}** generated the {sort_label} {metric} of **{top_val}**."

        # Growth rate answer
        if plan.intent == AnalysisIntent.GROWTH_RATE:
            dim = plan.dimensions[0] if plan.dimensions else "period"
            metric = plan.metrics[0] if plan.metrics else "value"
            growth_col = f"{metric}_growth_pct"
            
            # Find item with maximum positive growth
            max_growth_row = max(evidence.data, key=lambda x: x.get(growth_col, -999999) if x.get(growth_col) is not None else -999999)
            winner = max_growth_row.get(dim, "N/A")
            winner_pct = max_growth_row.get(growth_col, 0)
            return f"**{winner}** recorded the fastest growth with a **{winner_pct}%** change in {metric}."

        # Group comparison answer
        if plan.intent in [AnalysisIntent.GROUP_COMPARISON, AnalysisIntent.SIMPLE_AGGREGATION]:
            dim = plan.dimensions[0] if plan.dimensions else "Category"
            metric = plan.metrics[0] if plan.metrics else "metric"
            top_item = first_row.get(dim, "Unknown")
            top_val = first_row.get(metric, "N/A")
            return f"Comparison across {data_count} {dim} segments shows **{top_item}** leads with **{top_val}** in {metric}."

        # Percentage share answer
        if plan.intent == AnalysisIntent.PERCENTAGE_SHARE:
            dim = plan.dimensions[0] if plan.dimensions else "Category"
            metric = plan.metrics[0] if plan.metrics else "metric"
            share_col = f"{metric}_share_pct"
            top_item = first_row.get(dim, "Unknown")
            top_share = first_row.get(share_col, "N/A")
            return f"**{top_item}** accounts for the largest share at **{top_share}%** of total {metric}."

        # Default structured explanation
        summary_rows = [f"- **{r.get(plan.dimensions[0], 'Item')}**: {r.get(plan.metrics[0], 'N/A')}" for r in evidence.data[:3]]
        return f"Calculated analytical query over {evidence.row_count_after_filter} rows:\n" + "\n".join(summary_rows)

class VisualizationBuilder:
    @staticmethod
    def build_spec(plan: AnalysisPlan, evidence: EvidenceTable) -> Optional[VisualizationSpec]:
        if plan.visualization == VisualizationType.NONE or not evidence.data:
            return None

        # Choose x axis key and y axis keys
        x_key = plan.dimensions[0] if plan.dimensions else None
        if not x_key and evidence.data:
            x_key = list(evidence.data[0].keys())[0]

        y_keys = plan.metrics
        if not y_keys and evidence.data:
            y_keys = [k for k in evidence.data[0].keys() if k != x_key]

        series = [VisualizationSeries(name=m.replace("_", " ").title(), data_key=m) for m in y_keys]

        title = f"{plan.intent.value.replace('_', ' ').title()} - {', '.join([m.title() for m in y_keys])}"
        if x_key:
            title += f" by {x_key.title()}"

        return VisualizationSpec(
            type=plan.visualization,
            title=title,
            x_axis_key=x_key,
            y_axis_keys=y_keys,
            series=series,
            data=evidence.data
        )
