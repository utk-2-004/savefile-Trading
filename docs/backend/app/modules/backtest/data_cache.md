# data_cache.py

## ELI5 Summary
When you run a backtest on Bitcoin from January to March, the system downloads thousands of price candles from Binance. If you tweak your strategy and run the exact same backtest again a second later, this file intercepts the request and says, "Wait, I already have this saved in memory!" returning it instantly without bothering Binance again.

## Industry-Level Documentation

### 1. Overview
`app/modules/backtest/data_cache.py` implements an in-memory Least Recently Used (LRU) Cache wrapped around the historical market data providers. It prevents rate-limit exhaustion and dramatically speeds up iterative strategy optimization by serving historical K-lines from RAM.

### 2. Nomenclature & Structure
- **TTLCache**: Time-To-Live Cache. Ensures that data doesn't sit in memory forever, eventually freeing up RAM and allowing fresh data (for recent intervals) to be fetched.
- **Cache Key**: A deterministic MD5 hash composed of the `market`, `symbol`, `interval`, `start_date`, and `end_date`.

### 3. Dependencies & Imports
- **cachetools**: `TTLCache`.
- **Market Data**: `get_market_data_provider` (dynamically resolves the provider, e.g., Binance).

### 4. Key Components / Functions / Classes

#### `_make_cache_key(...)`
- Generates a unique string identifier for the requested timeframe and hashes it to prevent massively long dictionary keys.

#### `get_historical_data(...)`
- **Purpose**: The primary proxy method.
- **Logic**:
  1. Computes the cache key.
  2. Acquires an `asyncio.Lock()` to check the cache safely.
  3. If found, returns the list of `OHLCV` dataclasses instantly.
  4. If a miss, releases the lock (to allow other concurrent backtests to check their keys) and initiates the heavy network request to Binance.
  5. Upon completion, re-acquires the lock, stores the result, and returns.

#### `invalidate_cache()` / `cache_stats()`
- Administrative helpers to forcibly evict data or monitor RAM usage.

### 5. Execution Flow / Logic
1. User clicks "Run Backtest" for BTCUSDT 1h, Jan 1-Jan 10.
2. `get_historical_data` checks memory. It's a MISS.
3. It asks Binance via `fetch_klines`. Binance takes 1.5 seconds.
4. Data is stored in `_cache["hash_123"]`.
5. User changes RSI from 14 to 15 and clicks "Run" again.
6. `get_historical_data` checks memory. It's a HIT.
7. Data is returned in 0.001 seconds.
