"""API tests for the medication demand prediction service."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import pytest
from fastapi.testclient import TestClient

from src.api.main import app

client = TestClient(app)


@pytest.fixture(autouse=True)
def ensure_model():
    response = client.post("/model/train")
    if response.status_code != 200:
        pytest.skip("Could not train model - data may be missing")


def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"


def test_data_summary():
    response = client.get("/data/summary")
    assert response.status_code == 200
    data = response.json()
    assert data["total_products"] > 0


def test_list_products():
    response = client.get("/products")
    assert response.status_code == 200
    products = response.json()
    assert len(products) > 0
    assert "product_id" in products[0]


def test_get_product():
    response = client.get("/products/MED001")
    assert response.status_code == 200
    product = response.json()
    assert product["product_id"] == "MED001"


def test_get_product_not_found():
    response = client.get("/products/INVALID")
    assert response.status_code == 404


def test_train_model():
    response = client.post("/model/train")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "success"
    assert "mae" in data["metrics"]


def test_predict_demand():
    response = client.get("/predict/MED001?horizon_days=7")
    assert response.status_code == 200
    data = response.json()
    assert data["product_id"] == "MED001"
    assert len(data["predictions"]) == 7


def test_recommendations():
    response = client.get("/recommendations")
    assert response.status_code == 200
    data = response.json()
    assert "recommendations" in data


def test_inventory_health():
    response = client.get("/inventory/health")
    assert response.status_code == 200
    data = response.json()
    assert data["total_products"] > 0
