from fastapi.testclient import TestClient
from ai_data_analyst_decision_intelligence.api import app

client = TestClient(app)

def test_health():
    assert client.get("/health").json()["status"] == "ok"

def test_grouped_aggregation_parameters_reach_core():
    response = client.post("/analyze", json={"records":[
        {"region":"west","revenue":4},{"region":"east","revenue":3},
        {"region":"west","revenue":6}],
        "metric":"revenue","group_by":"region","aggregation":"avg"})
    assert response.status_code == 200
    assert [r["value"] for r in response.json()["result"]] == [3.0,5.0]

def test_unsafe_identifier_is_rejected():
    response = client.post("/analyze", json={"records":[],"metric":"revenue; DROP TABLE users"})
    assert response.status_code == 400
