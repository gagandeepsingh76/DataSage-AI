import time
from typing import List, Dict, Any, Optional
from fastapi import APIRouter, UploadFile, File, HTTPException, status, Body
from pydantic import BaseModel

from app.utils.validators import validate_file_upload, sanitize_filename
from app.services.profiler import DatasetProfiler, sanitize_json_val
from app.services.storage import storage
from app.agents.planner import AgentPlanner
from app.tools.pandas_engine import PandasEngine
from app.services.grounding import VerificationEngine, AnswerSynthesizer, VisualizationBuilder
from app.schemas.profile import DatasetOverview
from app.schemas.response import QueryResponse

router = APIRouter(prefix="/api/datasets", tags=["datasets"])

class QueryRequest(BaseModel):
    question: str
    conversation_history: Optional[List[Dict[str, str]]] = None

@router.post("/upload", response_model=DatasetOverview, status_code=status.HTTP_201_CREATED)
async def upload_dataset(file: UploadFile = File(...)):
    filename = sanitize_filename(file.filename or "uploaded_dataset.csv")
    content = await file.read()
    
    is_valid, err_msg = validate_file_upload(filename, len(content))
    if not is_valid:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=err_msg)

    try:
        df, profile = DatasetProfiler.load_and_profile(content, filename)
    except ValueError as ve:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(ve))
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"Dataset profiling failed: {str(e)}")

    dataset_id = storage.save_dataset(filename, df, profile)
    profile.dataset_id = dataset_id
    return profile

@router.get("/{dataset_id}/profile", response_model=DatasetOverview)
def get_dataset_profile(dataset_id: str):
    session = storage.get_dataset(dataset_id)
    if not session:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Dataset session '{dataset_id}' not found.")
    return session.profile

@router.get("/{dataset_id}/preview")
def get_dataset_preview(dataset_id: str, limit: int = 50):
    session = storage.get_dataset(dataset_id)
    if not session:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Dataset session '{dataset_id}' not found.")
    
    preview_rows = []
    for record in session.df.head(limit).to_dict(orient="records"):
        preview_rows.append({str(k): sanitize_json_val(v) for k, v in record.items()})

    return {
        "dataset_id": dataset_id,
        "filename": session.filename,
        "total_rows": len(session.df),
        "returned_rows": len(preview_rows),
        "columns": list(session.df.columns),
        "rows": preview_rows
    }

@router.post("/{dataset_id}/query", response_model=QueryResponse)
def query_dataset(dataset_id: str, payload: QueryRequest):
    session = storage.get_dataset(dataset_id)
    if not session:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Dataset session '{dataset_id}' not found.")

    start_time = time.time()
    question = payload.question.strip()
    if not question:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Question cannot be empty.")

    # 1. AI Planning
    plan, planner_warnings = AgentPlanner.create_plan(question, session.profile, payload.conversation_history)

    # 2. Deterministic Pandas Computation
    records, evidence, exec_warnings = PandasEngine.execute_plan(session.df, plan)

    all_warnings = planner_warnings + exec_warnings

    # 3. Verification Engine
    verification = VerificationEngine.verify(plan, evidence, all_warnings)

    # 4. Grounded Answer Synthesis
    answer = AnswerSynthesizer.compose_answer(question, plan, evidence, verification)

    # 5. Visualization Specification
    visualization_spec = VisualizationBuilder.build_spec(plan, evidence)

    elapsed_ms = round((time.time() - start_time) * 1000, 2)

    return QueryResponse(
        question=question,
        answer=answer,
        analysis_plan=plan,
        verification=verification,
        evidence=evidence,
        visualization=visualization_spec,
        warnings=all_warnings,
        execution_time_ms=elapsed_ms
    )

@router.delete("/{dataset_id}")
def delete_dataset(dataset_id: str):
    success = storage.delete_dataset(dataset_id)
    if not success:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Dataset session '{dataset_id}' not found.")
    return {"message": f"Dataset session '{dataset_id}' successfully deleted."}
