# Telegram Mini App — FastAPI On-Chain DEX Tracker (`tma-fastapi-onchain-tracker`)

Production-ready **Telegram Mini App (TMA)** starter built with **FastAPI**, **HMAC-SHA256 `initData` cryptographic verification**, real-time DEX liquidity tracking, and **Telegram Stars (`XTR`)** invoice endpoints.

## Key Features
- **Cryptographic Auth (`tg_auth.py`):** validates `X-Telegram-Init-Data` signatures against `BOT_TOKEN` using official `WebAppData` HMAC-SHA256 verification.
- **Live DEX Tracker (`/api/pairs`):** aggregates top liquidity pools by token symbol with zero paid API keys.
- **Telegram Stars Payment Flow (`/api/invoice`):** creates structured `XTR` invoice payloads ready for `WebApp.openInvoice`.
- **Adaptive Telegram UI (`static/index.html`):** integrates `telegram-web-app.js` and syncs with user `themeParams`.

## Quickstart & Tests
```bash
pip install -r requirements.txt
pytest -v
uvicorn app:app --reload
```