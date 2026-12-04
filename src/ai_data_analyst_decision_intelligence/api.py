"""HTTP interface for deterministic metrics and governed natural-language analytics."""
from typing import Any
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from . import core
from .nlq import plan_question
from .query_engine import DuckDBAnalytics

app = FastAPI(
    title="AI Data Analyst & Decision Intelligence Platform",
    version="1.2.0",
    description="Governed natural-language analytics over an approved DuckDB semantic layer.",
)

class AnalyzeRequest(BaseModel):
    records: list[dict[str, Any]]
    metric: str = "revenue"
    group_by: str | None = None
    aggregation: str = "sum"

class AskRequest(BaseModel):
    records: list[dict[str, Any]]
    question: str

@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "service": "ai_data_analyst_decision_intelligence"}

@app.post("/analyze")
def analyze(payload: AnalyzeRequest) -> dict[str, Any]:
    errors = core.validate_records(payload.records)
    if errors:
        raise HTTPException(status_code=422, detail=errors)
    try:
        result = core.analyze(payload.records, metric=payload.metric, group_by=payload.group_by,
                              aggregation=payload.aggregation)
        return {"result": result}
    except (ValueError, KeyError, TypeError) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

@app.post("/ask")
def ask(payload: AskRequest) -> dict[str, Any]:
    if not payload.records:
        raise HTTPException(status_code=422, detail="records cannot be empty")
    try:
        plan = plan_question(payload.question)
        engine = DuckDBAnalytics()
        loaded = engine.load_records(payload.records)
        result = engine.execute(plan)
        return {"question": payload.question, "plan": plan, "rows_loaded": loaded, "result": result}
    except RuntimeError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except (ValueError, KeyError, TypeError) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
