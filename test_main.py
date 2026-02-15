"""Tests for AllergenShield — allergen engine + API endpoints."""
import pytest
from fastapi.testclient import TestClient
from allergen_engine import analyze_ingredients, sanitize_input
from main import app

client = TestClient(app)


def test_detect_common_allergens():
    r = analyze_ingredients("Contains milk, wheat flour, egg, soy lecithin")
    assert "milk" in r["allergens_found"]
    assert "wheat" in r["allergens_found"]
    assert "egg" in r["allergens_found"]
    assert "soy" in r["allergens_found"]
    assert r["allergen_count"] == 4
    assert r["risk_level"] == "MODERATE"


def test_detect_hidden_allergens():
    r = analyze_ingredients("Ingredients: water, casein, semolina, tahini")
    assert "milk" in r["allergens_found"]
    assert "casein" in r["allergens_found"]["milk"]
    assert "wheat" in r["allergens_found"]
    assert "sesame" in r["allergens_found"]
    assert r["allergen_count"] == 3


def test_personal_allergy_alert_high_risk():
    r = analyze_ingredients(
        "Contains peanut butter and milk chocolate",
        user_allergens=["peanut", "milk"],
    )
    assert len(r["personal_alerts"]) == 2
    assert r["risk_level"] == "HIGH"


def test_cross_contamination_detection():
    r = analyze_ingredients("Flour, sugar. May contain traces of nuts.")
    assert len(r["cross_contamination_warnings"]) >= 1
    assert any("may contain" in w for w in r["cross_contamination_warnings"])


def test_safe_product_low_risk():
    r = analyze_ingredients("Ingredients: water, rice, salt, pepper")
    assert r["allergen_count"] == 0
    assert r["risk_level"] == "LOW"
    assert r["personal_alerts"] == []


def test_input_validation_too_long():
    with pytest.raises(ValueError, match="too long"):
        analyze_ingredients("a" * 5001)


def test_input_validation_empty():
    with pytest.raises(ValueError, match="Empty"):
        analyze_ingredients("   ")


def test_sanitize_strips_control_chars():
    clean = sanitize_input("milk\x00\x01 eggs")
    assert "\x00" not in clean
    assert "milk" in clean and "eggs" in clean


def test_api_analyze_endpoint():
    resp = client.post("/api/v1/analyze", json={"text": "milk, eggs, wheat"})
    assert resp.status_code == 200
    body = resp.json()
    assert body["success"] is True
    assert body["data"]["allergen_count"] >= 3


def test_api_health():
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.json()["status"] == "ok"


def test_api_batch_endpoint():
    items = [
        {"text": "milk chocolate"},
        {"text": "rice, water, salt"},
    ]
    resp = client.post("/api/v1/batch", json=items)
    assert resp.status_code == 200
    body = resp.json()
    assert body["count"] == 2
    assert body["results"][0]["data"]["allergen_count"] >= 1
    assert body["results"][1]["data"]["allergen_count"] == 0


def test_api_batch_limit():
    items = [{"text": "milk"} for _ in range(11)]
    resp = client.post("/api/v1/batch", json=items)
    assert resp.status_code == 400
