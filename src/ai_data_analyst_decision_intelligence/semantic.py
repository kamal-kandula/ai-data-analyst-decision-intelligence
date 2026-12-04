"""Governed semantic catalog: only approved metrics and dimensions are queryable."""
METRICS = {
    "revenue": {"column": "revenue", "default_aggregation": "sum", "description": "Total recognized order revenue"},
    "orders": {"column": "order_id", "default_aggregation": "count_distinct", "description": "Distinct order count"},
    "average_order_value": {"column": "revenue", "default_aggregation": "avg", "description": "Average revenue per order"},
}
DIMENSIONS = {
    "region": "region",
    "channel": "channel",
    "product_category": "product_category",
    "order_month": "order_month",
}
AGGREGATIONS = {"sum", "avg", "count", "min", "max", "count_distinct"}


def validate_plan(plan: dict) -> dict:
    if not isinstance(plan, dict):
        raise ValueError("query plan must be an object")
    metric = plan.get("metric")
    dimension = plan.get("dimension")
    aggregation = plan.get("aggregation") or METRICS.get(metric, {}).get("default_aggregation")
    if metric not in METRICS:
        raise ValueError(f"metric must be one of {sorted(METRICS)}")
    if dimension is not None and dimension not in DIMENSIONS:
        raise ValueError(f"dimension must be one of {sorted(DIMENSIONS)} or null")
    if aggregation not in AGGREGATIONS:
        raise ValueError(f"aggregation must be one of {sorted(AGGREGATIONS)}")
    compatible = {
        "revenue": {"sum", "avg", "count", "min", "max"},
        "orders": {"count", "count_distinct"},
        "average_order_value": {"avg"},
    }
    if aggregation not in compatible[metric]:
        raise ValueError(f"aggregation {aggregation} is not compatible with metric {metric}")
    return {"metric": metric, "dimension": dimension, "aggregation": aggregation}
