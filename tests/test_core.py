import pytest
from ai_data_analyst_decision_intelligence.core import analyze, validate_records, validate_sql_identifier

def test_grouped_sum_and_order():
 rows=[{"region":"west","revenue":4},{"region":"east","revenue":3},{"region":"west","revenue":6}]
 assert [x["value"] for x in analyze(rows,group_by="region")] == [3.0,10.0]
def test_average_count_min_max():
 rows=[{"v":2},{"v":4}]
 assert analyze(rows,"v",aggregation="avg")[0]["value"]==3
 assert analyze(rows,"v",aggregation="count")[0]["value"]==2
 assert analyze(rows,"v",aggregation="min")[0]["value"]==2
 assert analyze(rows,"v",aggregation="max")[0]["value"]==4
def test_skips_missing_and_bad_numeric_values():
 assert analyze([{"v":2},{},{"v":"bad"}],"v")[0]["row_count"]==1
def test_empty_input(): assert analyze([],"revenue")==[]
def test_invalid_aggregation():
 with pytest.raises(ValueError): analyze([],aggregation="median")
def test_sql_identifier_guard():
 assert validate_sql_identifier("net_revenue")=="net_revenue"
 with pytest.raises(ValueError): validate_sql_identifier("revenue; DROP TABLE users")
def test_record_validation_rejects_non_objects_and_nan():
 assert len(validate_records([None,{"v":float("nan")}]))==2
def test_boolean_is_not_treated_as_number(): assert analyze([{"v":True}],"v")==[]
def test_metric_identifier_is_validated():
 with pytest.raises(ValueError): analyze([],"revenue amount")


def test_semantic_catalog_accepts_only_approved_metrics_and_dimensions():
    from ai_data_analyst_decision_intelligence.semantic import validate_plan

    assert validate_plan({"metric": "revenue", "dimension": "region"}) == {
        "metric": "revenue", "dimension": "region", "aggregation": "sum"
    }
    with pytest.raises(ValueError):
        validate_plan({"metric": "salary", "dimension": "region"})
    with pytest.raises(ValueError):
        validate_plan({"metric": "revenue", "dimension": "email"})


def test_semantic_catalog_rejects_incompatible_aggregation():
    from ai_data_analyst_decision_intelligence.semantic import validate_plan

    with pytest.raises(ValueError):
        validate_plan({"metric": "orders", "aggregation": "sum"})
