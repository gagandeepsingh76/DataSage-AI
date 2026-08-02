from app.schemas.analysis_plan import AnalysisPlan, AnalysisIntent, AggregationType
from app.schemas.response import EvidenceTable
from app.schemas.verification import VerificationStatus
from app.services.grounding import VerificationEngine

def test_verification_passed():
    plan = AnalysisPlan(
        intent=AnalysisIntent.SIMPLE_AGGREGATION,
        metrics=["revenue"],
        aggregation=AggregationType.SUM,
        reasoning_summary="Total revenue calculation"
    )

    evidence = EvidenceTable(
        columns_used=["revenue"],
        row_count_before_filter=10,
        row_count_after_filter=10,
        data=[{"revenue": 1500.0}],
        column_types={"revenue": "float64"}
    )

    result = VerificationEngine.verify(plan, evidence, [])
    assert result.status == VerificationStatus.VERIFIED
    assert result.is_valid is True
    assert result.confidence_score == 1.0

def test_verification_empty_data():
    plan = AnalysisPlan(
        intent=AnalysisIntent.SIMPLE_AGGREGATION,
        metrics=["revenue"],
        aggregation=AggregationType.SUM,
        reasoning_summary="Total revenue calculation"
    )

    evidence = EvidenceTable(
        columns_used=["revenue"],
        row_count_before_filter=10,
        row_count_after_filter=0,
        data=[],
        column_types={"revenue": "float64"}
    )

    result = VerificationEngine.verify(plan, evidence, ["No rows matched filter."])
    assert result.status in [VerificationStatus.INSUFFICIENT_DATA, VerificationStatus.INVALID_QUESTION]
    assert result.is_valid is False
