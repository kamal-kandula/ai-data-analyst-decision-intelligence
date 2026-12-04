"""Read-only DuckDB execution over a governed analytics semantic layer."""
from __future__ import annotations
from typing import Any, Sequence
from .semantic import DIMENSIONS, METRICS, validate_plan

class DuckDBAnalytics:
    def __init__(self, database: str = ":memory:"):
        try:
            import duckdb
        except ImportError as exc:
            raise RuntimeError("DuckDB support requires pip install -e '.[analytics]'") from exc
        self.connection = duckdb.connect(database=database)

    def load_records(self, records: Sequence[dict[str, Any]]) -> int:
        if not records:
            self.connection.execute("CREATE OR REPLACE TABLE orders (order_id VARCHAR, revenue DOUBLE, region VARCHAR, channel VARCHAR, product_category VARCHAR, order_month VARCHAR)")
            return 0
        required = {"order_id", "revenue"}
        if not required.issubset(records[0]):
            raise ValueError(f"records must include {sorted(required)}")
        import pandas as pd
        frame = pd.DataFrame(records)
        for column in ("region", "channel", "product_category", "order_month"):
            if column not in frame:
                frame[column] = "unknown"
        frame["order_id"] = frame["order_id"].astype(str)
        frame["revenue"] = pd.to_numeric(frame["revenue"], errors="coerce")
        if frame["revenue"].isna().any():
            raise ValueError("revenue must be numeric and non-null")
        self.connection.register("_incoming_orders", frame)
        self.connection.execute("CREATE OR REPLACE TABLE orders AS SELECT order_id, revenue, region, channel, product_category, order_month FROM _incoming_orders")
        self.connection.unregister("_incoming_orders")
        return len(frame)

    def execute(self, plan: dict) -> list[dict[str, Any]]:
        safe = validate_plan(plan)
        column = METRICS[safe["metric"]]["column"]
        aggregation = safe["aggregation"]
        if aggregation == "count_distinct":
            expression = f"COUNT(DISTINCT {column})"
        else:
            expression = f"{aggregation.upper()}({column})"
        dimension = safe["dimension"]
        if dimension:
            field = DIMENSIONS[dimension]
            sql = f"SELECT {field} AS dimension, {expression} AS value FROM orders GROUP BY {field} ORDER BY {field}"
        else:
            sql = f"SELECT {expression} AS value FROM orders"
        return self.connection.execute(sql).fetchdf().to_dict(orient="records")
