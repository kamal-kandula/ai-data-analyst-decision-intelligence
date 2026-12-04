"""HTTP interface for validated, deterministic metric aggregation."""
from typing import Any
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from . import core

app = FastAPI(title="AI Data Analyst & Decision Intelligence Platform", version="1.1.0",
              description="Deterministic aggregation over supplied records with validated field identifiers.")

class AnalyzeRequest(BaseModel):
    records: list[dict[str, Any]]
    metric: str = "revenue"
    group_by: str | None = None
    aggregation: str = "sum"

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
