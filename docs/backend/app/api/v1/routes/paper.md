# paper.py

## ELI5 Summary
This is the sandbox API. It grabs your simulated testnet bots, reads the fake ledger of trades they've made, and builds the data points needed to draw your simulated portfolio growth chart.

## Industry-Level Documentation

### 1. Overview
`app/api/v1/routes/paper.py` serves the data requirements of the frontend `PaperTradingPage`. It filters queries exclusively for the `TESTNET` environment and manages the lifecycle of Binance Testnet API keys.

### 2. Nomenclature & Structure
- **Graceful Failures**: The portfolio endpoint attempts to hit the Binance Testnet live to get the absolute latest balance. Because the Binance Testnet is notoriously unstable, if CCXT throws an error, the endpoint swallows it, logs a warning, and gracefully serves the DB-backed snapshot data instead of failing the whole request.

### 3. Dependencies & Imports
- **Database**: `PaperTradeLedgerModel`, `BotModel`, `PortfolioHistoryModel`.
- **CCXT**: `get_binance_testnet_client`.

### 4. Key Components / Functions / Classes

#### `GET /bots`
- **Purpose**: Fetches bots explicitly tagged `environment == "TESTNET"`. Calculates human-readable uptime strings (e.g., "2d 4h") and aggregates state PnL.

#### `GET /ledger`
- **Purpose**: Fetches the simulated trade log by joining `PaperTradeLedgerModel` with `BotModel` to retrieve the human-readable bot names associated with each trade.

#### `POST /keys` & `DELETE /keys`
- **Purpose**: Secure credential management for the sandbox. The POST endpoint actively tests the keys by calling `exchange.fetch_balance()` before saving them to the DB, ensuring the user doesn't save invalid credentials.

#### `GET /portfolio?tf=1D`
- **Purpose**: Generates the equity curve time-series data for the Recharts frontend.
- **Logic**: Filters `PortfolioHistoryModel` based on the timeframe (`tf`), formats the timestamps, and appends a real-time CCXT fetch (if successful) to the end of the array to ensure the chart line connects precisely to "Right Now".

### 5. Execution Flow / Logic
1. User loads Paper Trading Lab.
2. Frontend calls `GET /portfolio`.
3. Router checks DB for `PortfolioHistoryModel` rows in the last 24 hours.
4. Router decrypts keys and pings Binance Testnet for current balance.
5. Formats DB rows into `[{"name": "12:00", "equity": 1000}, ...]`.
6. Appends live ping `{"name": "14:32", "equity": 1005}`.
7. Returns JSON to render the area chart.
