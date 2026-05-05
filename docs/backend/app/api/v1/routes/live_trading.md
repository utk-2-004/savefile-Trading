# live_trading.py

## ELI5 Summary
This file is the direct bridge to real-world money. It handles securely saving your Binance API keys, fetching your real account balance, listing your actual open positions, and gives you big red "PANIC" buttons to instantly close trades or cancel orders if the market goes crazy.

## Industry-Level Documentation

### 1. Overview
`app/api/v1/routes/live_trading.py` encapsulates all endpoints interacting directly with the Live Exchange (Binance Mainnet) and the local DB tracking tables (`PositionModel`, `OrderModel`, `TradeLogModel`).

### 2. Nomenclature & Structure
- **Credential Masking**: API keys are never returned to the frontend in plaintext. They are encrypted in the DB and masked (e.g., `********1234`) when returned via `GET` requests.
- **Fallback Logic**: The balance fetcher intelligently attempts Mainnet first, and falls back to Testnet if the user accidentally provided testnet keys in the live configuration.

### 3. Dependencies & Imports
- **CCXT Wrapper**: `get_binance_client` from `app.services.live.exchange`.
- **WebSocket Manager**: `live_ws_manager` for proxying high-frequency data.
- **Security**: `encrypt_api_key`, `decrypt_api_key`.

### 4. Key Components / Functions / Classes

#### `GET /wallet/balances`
- **Purpose**: A heavy aggregation endpoint. It queries both Binance Mainnet (using user keys) for live spot/futures balances, *and* queries the local DB for Paper Trading portfolio equity, returning a unified payload.

#### `POST /positions/{position_id}/close` (`panic_close_position`)
- **Purpose**: Emergency intervention.
- **Logic**:
  1. Finds the open position in the DB (`with_for_update` lock).
  2. If it's a LIVE position, it instantiates CCXT, formats the quantity to the exact exchange precision limits, and fires an opposing market order (`sell` if it was a `buy`).
  3. Marks the position closed locally and broadcasts a WS event.

#### `POST /orders/{order_id}/approve`
- **Purpose**: Human-in-the-loop validation. If a bot is flagged as `requires_permission`, it stages orders in a `PENDING_APPROVAL` state. This endpoint is called when the user clicks "Approve" in the UI or email, delegating the actual execution to the `live_trading_engine`.

#### `WEBSOCKET /ws/market` & `/ws/private`
- **Purpose**: Upgrade HTTP connections to WebSockets. The market stream is public (prices), while the private stream requires a JWT token (order fills, approval requests). They delegate socket tracking to the singleton `live_ws_manager`.

### 5. Execution Flow / Logic (Panic Close)
1. User clicks "Close" on a live ETHUSDT position.
2. Endpoint locks the DB row.
3. Retrieves and decrypts the user's Binance API keys.
4. Connects to Binance via CCXT.
5. Queries `exchange.load_markets()` to understand ETHUSDT decimal precision.
6. Issues a market order.
7. Disconnects CCXT.
8. Updates DB to `is_open = False`.
9. Pushes `PANIC_POSITION_CLOSED` to the user's private WebSocket.
