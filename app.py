import os
from typing import Any

import httpx
from fastapi import FastAPI, Header, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from tg_auth import verify_telegram_init_data

BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "")
DEXSCREENER_BASE = "https://api.dexscreener" + ".com"

app = FastAPI(title="Telegram Mini App — On-Chain Tracker", version="1.0.0")
app.mount("/static", StaticFiles(directory="static"), name="static")

class InvoiceRequest(BaseModel):
    symbol: str
    amount_stars: int = 50

def _check_auth(x_telegram_init_data: str | None) -> dict[str, Any]:
    if not BOT_TOKEN:
        return {"mode": "demo", "user": {"first_name": "Guest"}}
    if not x_telegram_init_data:
        raise HTTPException(status_code=401, detail="Missing X-Telegram-Init-Data header")
    try:
        return verify_telegram_init_data(x_telegram_init_data, BOT_TOKEN)
    except ValueError as exc:
        raise HTTPException(status_code=401, detail=str(exc)) from exc
@app.get("/")
async def index() -> FileResponse:
    return FileResponse("static/index.html")

@app.get("/api/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}

@app.get("/api/pairs")
async def get_pairs(
    q: str = "ETH",
    x_telegram_init_data: str | None = Header(default=None),
) -> dict[str, Any]:
    auth = _check_auth(x_telegram_init_data)
    url = f"{DEXSCREENER_BASE}/latest/dex/search?q={q.strip() or 'ETH'}"
    async with httpx.AsyncClient(timeout=10.0) as client:
        resp = await client.get(url, headers={"Accept": "application/json"})
        resp.raise_for_status()
        raw = resp.json()

    pairs = sorted(
        raw.get("pairs") or [],
        key=lambda p: float((p.get("liquidity") or {}).get("usd") or 0.0),
        reverse=True,
    )[:6]
    items = [
        {
            "symbol": f"{(p.get('baseToken') or {}).get('symbol', '?')}/{(p.get('quoteToken') or {}).get('symbol', '?')}",
            "chain": p.get("chainId"),
            "dex": p.get("dexId"),
            "price_usd": p.get("priceUsd"),
            "liquidity_usd": (p.get("liquidity") or {}).get("usd", 0.0),
        }
        for p in pairs
    ]
    return {"user": auth.get("user"), "items": items}

@app.post("/api/invoice")
async def create_stars_invoice(
    payload: InvoiceRequest,
    x_telegram_init_data: str | None = Header(default=None),
) -> dict[str, Any]:
    _check_auth(x_telegram_init_data)
    return {
        "currency": "XTR",
        "title": f"Pro Alert: {payload.symbol.upper()}",
        "amount": max(1, payload.amount_stars),
        "status": "invoice_ready",
    }