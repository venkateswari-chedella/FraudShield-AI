from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health():

    response = client.get("/health")

    assert response.status_code == 200


def test_analyse():

    response = client.post(
        "/api/analyse",
        json={
            "login_hour": 14,
            "failed_logins_24h": 0,
            "new_device": 0,
            "new_location": 0,
            "transaction_amount": 500,
            "transactions_last_hour": 1,
            "account_age_days": 400
        }
    )

    assert response.status_code == 200

    assert "risk_level" in response.json()
