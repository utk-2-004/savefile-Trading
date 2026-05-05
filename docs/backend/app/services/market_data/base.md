# base.py

## ELI5 Summary
This file is an architectural blueprint. It defines exactly what a "Market Data Provider" (like Binance or a stock broker) needs to look like in code. It forces every data provider to return the exact same format (Open, High, Low, Close, Volume) so that the backtesting engine doesn't have to care whether the data came from Binance or the Indian Stock Market.

## Industry-Level Documentation

### 1. Overview
`app/services/market_data/base.py` defines the `MarketDataProvider` Abstract Base Class (ABC) and the core `OHLCV` dataclass. It establishes the dependency inversion contract that decouples the Backtesting Engine (Module 2) from specific third-party APIs.

### 2. Nomenclature & Structure
- **OHLCV**: The standard acronym for Open, High, Low, Close, Volume K-line data.
- **Extensibility**: By programming to the `MarketDataProvider` interface rather than a concrete implementation, the platform supports the seamless addition of Indian brokers (SRS §1.4 Future Scope) without requiring modifications to the core statistical engine.

### 3. Dependencies & Imports
- **Standard Library**: `abc` (Abstract Base Classes), `dataclasses`, `datetime`.

### 4. Key Components / Functions / Classes

#### `OHLCV` (Dataclass)
- **Purpose**: A lightweight, memory-efficient data structure representing a single candlestick.
- **Fields**:
  - `timestamp`: Stored as a normalized ISO-8601 UTC string.
  - `open`, `high`, `low`, `close`, `volume`: Stored strictly as Python `float` primitives.

#### `MarketDataProvider` (ABC)
- **Purpose**: The contract that all concrete exchange adapters must implement.
- **Abstract Methods**:
  - `fetch_klines(symbol, interval, start_date, end_date) -> List[OHLCV]`: The primary method for historical data ingestion. The docstring enforces that concrete implementations *must* handle their own API pagination internally and return a contiguous, time-ascending list of bars.
  - `validate_symbol(symbol) -> bool`: A utility method used by the router to verify if a user-supplied ticker symbol is valid for that specific provider before initiating a heavy backtest.
