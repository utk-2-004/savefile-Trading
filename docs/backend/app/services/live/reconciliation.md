# reconciliation.py

## ELI5 Summary
Imagine the server crashes exactly when you place an order. When the server restarts, its internal database still says "Waiting for order to fill", but Binance might have already canceled or completed it. This script runs automatically every time the server turns on. It asks Binance "What is actually open right now?", compares it to the local database, and fixes any mismatches so the app never gets stuck showing ghost orders.

## Industry-Level Documentation

### 1. Overview
`app/services/live/reconciliation.py` is a critical resilience routine executed during the FastAPI application lifespan startup. It prevents state drift between the local PostgreSQL database and the Binance exchange by verifying the true status of open orders and positions.

### 2. Nomenclature & Structure
- **Non-destructive**: The reconciliation logic is strictly state-updating. It will mutate a local status from `OPEN` to `CANCELLED`, but it will *never* delete a row, nor will it artificially insert rows for trades executed outside the platform. This guarantees a secure audit trail.
- **Fail-safe**: Wrapped in strict `asyncio.wait_for` timeouts. If the Binance API is degraded or unreachable, the startup sequence ignores the error and boots normally rather than causing a catastrophic failure loop.

### 3. Dependencies & Imports
- **Models**: `OrderModel`, `PositionModel`, `UserSettingsModel`.
- **Exchange**: `get_binance_client`.

### 4. Key Components / Functions / Classes

#### `_reconcile_user(user_id, api_key, secret)`
- **Purpose**: Heals state drift for a single user.
- **Logic**:
  1. Instantiates CCXT and fetches all currently open orders from Binance via `fetch_open_orders()`.
  2. Queries the local DB for all `OrderModel` rows where `status == "OPEN"`.
  3. If a local order is not in the live Binance list, it marks the local order as `CANCELLED`.
  4. Queries the local DB for all `PositionModel` rows where `is_open == True`.
  5. It builds a set of symbols that currently have open orders. If a local position is open, but Binance reports no live orders for that symbol, the script safely assumes the position was closed/liquidated while the server was down, and updates `is_open = False`.

#### `run_startup_reconciliation()`
- **Purpose**: The main entry point called by the FastAPI lifespan manager in `app/main.py`.
- **Logic**: Iterates over all users who have configured `UserSettingsModel` with live API keys. It groups the `_reconcile_user` coroutines into an `asyncio.gather` pool to process all users concurrently.

### 5. Execution Flow / Logic
1. Server starts (Uvicorn boot).
2. Lifespan calls `await run_startup_reconciliation()`.
3. Script finds 5 users with Live Binance keys.
4. Dispatches 5 concurrent CCXT requests to `fetch_open_orders()`.
5. User A has a local order marked "OPEN", but CCXT returns `[]` (Binance canceled it).
6. Script updates User A's `OrderModel` row to `"CANCELLED"` and commits to DB.
7. Startup finishes, web server begins accepting HTTP requests with a perfectly healed state.
