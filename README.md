# AI Data Analyst & Decision Intelligence — Analytics Core

A deterministic analytics API for aggregating supplied structured records using a selected metric, grouping field, and aggregation function.

## Implemented

- Validate input records and numeric values.
- Validate field identifiers before they can be used in downstream query construction.
- Aggregate numeric metrics with sum, average, count, minimum, or maximum.
- Optionally group results by a supplied field.
- Expose metric, grouping, and aggregation choices through FastAPI.

This repository does not currently generate SQL with an LLM, connect to DuckDB or dbt, implement a semantic layer, or provide a Streamlit UI. It is a deterministic analytics core and API.

## Setup

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -e ".[dev]"
pytest -q
```

## Run the API

```bash
uvicorn ai_data_analyst_decision_intelligence.api:app --reload
```

Open http://127.0.0.1:8000/docs.

## Scope and limitations

Aggregation is performed in memory over records submitted with the request. There is no warehouse connector, query planner, user authorization, or persistent semantic catalog. Example data is synthetic.

## License

MIT