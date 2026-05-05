# tasks.py

## ELI5 Summary
This is the night watchman. It runs quietly in the background on an infinite loop. Every 15 minutes, it grabs the keys for everyone participating in Paper Trading, checks their fake Binance balances, and writes those numbers down so the frontend can draw a beautiful chart of their portfolio's growth over time.

## Industry-Level Documentation

### 1. Overview
`app/core/tasks.py` houses asynchronous background workers. Currently, it implements a periodic chron-like job that fetches and records portfolio snapshots for Paper Trading accounts to construct historical equity curves.

### 2. Nomenclature & Structure
- **Distributed Locks**: Uses Redis `SETNX` (Set if Not eXists) to ensure that if the FastAPI application is scaled horizontally across multiple Uvicorn workers, only *one* worker executes the snapshot query.

### 3. Dependencies & Imports
- **Asyncio**: `asyncio.sleep`.
- **Database**: `get_db`, `ApiKeyModel`, `PortfolioHistoryModel`.
- **External Services**: `get_binance_testnet_client` (CCXT wrapper) and `get_redis`.
- **Security**: `decrypt_api_key` to access CCXT credentials.

### 4. Key Components / Functions / Classes

#### `run_portfolio_snapshot()`
- **Purpose**: The core business logic for the snapshot routine.
- **Logic**:
  1. Opens an async database session.
  2. Queries `ApiKeyModel` for all users with configured keys.
  3. Iterates over the keys, decrypting them.
  4. Instantiates an async CCXT Binance client, fetches `fetch_balance()`, and extracts the total USDT value.
  5. Appends a new `PortfolioHistoryModel` object to a batch list.
  6. Performs a bulk `session.add_all()` and `commit()`.

#### `portfolio_snapshot_task()`
- **Purpose**: The infinite `while True` loop that orchestrates the execution interval and concurrency locking.
- **Logic**:
  1. Wakes up every 15 minutes.
  2. Attempts to write the key `"paper_snapshot_lock"` to Redis with a 14-minute expiration using `nx=True`.
  3. If `lock_acquired` is True (this worker won the race), it awaits `run_portfolio_snapshot()`.
  4. If `lock_acquired` is False (another worker already set the key), it skips execution.
  5. Sleeps for another 15 minutes.

### 5. Execution Flow / Logic
1. In `main.py`, the `lifespan` context manager calls `asyncio.create_task(portfolio_snapshot_task())`.
2. Worker 1 and Worker 2 both hit the `while True` loop simultaneously.
3. Both attempt the Redis `SETNX` command. Redis guarantees atomic operations, so Worker 1 gets a `True` response and Worker 2 gets a `False` response.
4. Worker 1 connects to the database, queries CCXT, and saves the rows. Worker 2 does nothing.
5. 14 minutes later, the Redis lock automatically expires.
6. 15 minutes later, the loop repeats, and a new race for the lock begins.
