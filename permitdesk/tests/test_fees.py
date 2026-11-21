from fastapi.testclient import TestClient
from fees.app import app

client = TestClient(app)

def test_get_tariffs():
    response = client.get("/tariffs")
    assert response.status_code == 200
    data = response.json()
    assert "tariffs" in data
    assert len(data["tariffs"]) > 0

def test_calculate_residential_fee():
    response = client.post("/fees/calculate", json={
        "floor_area_sqm": 100.0,
        "tier": "residential"
    })
    assert response.status_code == 200
    data = response.json()
    assert data["currency"] == "FCFA"
    # Base fee (10000) + rate (500 * 100) = 60000
    assert data["fee_fcfa"] == 60000.0

def test_calculate_invalid_tier_fails():
    response = client.post("/fees/calculate", json={
        "floor_area_sqm": 100.0,
        "tier": "invalid_tier"
    })
    assert response.status_code == 400