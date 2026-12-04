"""Governed semantic catalog: only approved metrics and dimensions are queryable."""
from __future__ import annotations

METRICS = {
    "revenue": {"expression": "SUM(revenue)", "description": "Total recognized order revenue"},
    "orders": {"expression": "COUNT(DISTINCT order_id)", "description": "Distinct order count"},
    "average_order_value": {"expression": "AVG(revenue)", "description": "Average revenue per order"},
}
DIMENSIONS = {
    "region": "region",
    "channel": "channel",
    "product_category": "product_category",
    "order_month": "order_month",
}
AGGREGATIONS = {"sum", "avg", "count", "min", "max"}


def validate_plan(plan: dict) -> dict:
    if not isinstance(plan, dict):
        raise ValueError("query plan must be an object")
    metric = plan.get("metric")
    dimension = plan.get("dimension")
    aggregation = plan.get("aggregation", "sum")
    if metric not in METRICS:
        raise ValueError(f"metric must be one of {sorted(METRICS)}")
    if dimension is not None and dimension not in DIMENSIONS:
        raise ValueError(f"dimension must be one of {sorted(DIMENSIONS)} or null")
    if aggregation not in AGGREGATIONS:
        raise ValueError(f"aggregation must be one of {sorted(AGGREGATIONS)}")
    return {"metric": metric, "dimension": dimension, "aggregation": aggregation}
