import hashlib
import hmac
import json
from urllib.parse import urlencode
from fastapi.testclient import TestClient
import app as app_module

client = TestClient(app_module.app)

def _sign_init_data(payload: dict[str, str], token: str) -> str:
    check_str = "\n".join(f"{k}={v}" for k, v in sorted(payload.items()))
    secret = hmac.new(b"WebAppData", token.encode(), hashlib.sha256).digest()
    sig = hmac.new(secret, check_str.encode(), hashlib.sha256).hexdigest()
    return urlencode({**payload, "hash": sig})

def test_health_and_ui():
    assert client.get("/api/health").json() == {"status": "ok"}
    resp = client.get("/")
    assert resp.status_code == 200
    assert "DEX Mini App Tracker" in resp.text

def test_hmac_auth_valid_and_invalid(monkeypatch):
    token = "123456:TEST_BOT_TOKEN"
    monkeypatch.setattr(app_module, "BOT_TOKEN", token)
    raw = {"auth_date": "1734500000", "user": json.dumps({"id": 42, "first_name": "Max"})}
    valid_header = _sign_init_data(raw, token)

    bad = client.post("/api/invoice", json={"symbol": "ETH"}, headers={"X-Telegram-Init-Data": "hash=deadbeef"})
    assert bad.status_code == 401

    ok = client.post("/api/invoice", json={"symbol": "ETH", "amount_stars": 50}, headers={"X-Telegram-Init-Data": valid_header})
    assert ok.status_code == 200
    assert ok.json()["currency"] == "XTR"