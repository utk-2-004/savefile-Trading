# binance.py

## ELI5 Summary
This is the actual code that talks to Binance to download historical price data. If you ask for 6 months of 1-minute Bitcoin data, it figures out how to ask Binance for that data in chunks of 1000 candles at a time, stitches them all together, and returns one massive, clean list to the backtester.

## Industry-Level Documentation

### 1. Overview
`app/services/market_data/binance.py` contains the `BinanceMarketData` concrete implementation of the `MarketDataProvider` ABC. It uses the public REST API (`/api/v3/klines`) to fetch historical cryptocurrency data, fulfilling SRS §1.2.

### 2. Nomenclature & Structure
- **Pagination Strategy**: Binance limits requests to 1000 bars. To paginate, the code reads the `close_time` of the 1000th bar, adds 1 millisecond, and uses that as the `startTime` for the next HTTP request, ensuring perfectly continuous data without overlap.
- **Resilience**: Implements an exponential backoff retry wrapper to gracefully handle Binance `429 Too Many Requests` rate limits without crashing the backtest.

### 3. Dependencies & Imports
- **httpx**: For asynchronous HTTP requests.
- **ccxt**: Specifically for the `get_binance_testnet_client` helper.
- **Models**: `OHLCV`, `MarketDataProvider`.

### 4. Key Components / Functions / Classes

#### `_parse_row(row)`
- **Purpose**: A hyper-optimized internal parser. Maps the raw 12-element array returned by Binance (which contains string representations of floats) into the typed `OHLCV` dataclass.

#### `BinanceMarketData.fetch_klines(...)`
- **Purpose**: The core ingestion loop.
- **Logic**:
  1. Converts the requested `start_date` and `end_date` into Unix millisecond timestamps.
  2. Opens an `httpx.AsyncClient`.
  3. Enters a `while current_start_ms <= end_ms` loop.
  4. Requests 1000 bars.
  5. Parses the returned arrays via `_parse_row`.
  6. Updates `current_start_ms = last_bar.close_time + 1`.
  7. Breaks the loop early if Binance returns fewer than 1000 bars (indicating the current time has been reached).

#### `BinanceMarketData.validate_symbol(symbol)`
- **Purpose**: Hits the `/api/v3/exchangeInfo` endpoint to verify the ticker (e.g., `BTCUSDT`) actually exists on Binance Spot.

#### `BinanceMarketData._get_with_retry(...)`
- **Purpose**: Robust HTTP GET wrapper.
- **Logic**: Attempts the request. If an `httpx.HTTPStatusError` occurs and the code is 429 or 5xx, it sleeps for `1.5 ^ attempt` seconds and tries again, up to 3 times. If all retries fail, it raises the exception.

### 5. Execution Flow / Logic
1. Engine calls `fetch_klines("BTCUSDT", "1d", 2024-01-01, 2024-01-10)`.
2. `start_ms` is calculated as Jan 1, `end_ms` as Jan 10.
3. `httpx.get` requests `limit=1000` starting at `start_ms`.
4. Binance returns 10 arrays.
5. `_parse_row` converts them to 10 `OHLCV` objects.
6. Since 10 < 1000, the pagination loop breaks.
7. The method returns the list of 10 objects to the backtesting engine.
