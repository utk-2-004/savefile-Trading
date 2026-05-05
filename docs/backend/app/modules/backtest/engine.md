# engine.py

## ELI5 Summary
This is the heart of the time machine. When you want to see how a strategy would have performed last year, this file fetches the historical prices, mathematically calculates every fake buy and sell order, figures out your final profit, and generates the interactive charts you see on the screen.

## Industry-Level Documentation

### 1. Overview
`app/modules/backtest/engine.py` orchestrates the simulation environment. It bridges the FastAPI async environment with the synchronous, heavy Pandas/numpy calculations performed by the `backtesting.py` library.

### 2. Nomenclature & Structure
- **Thread Pool**: Because `backtesting.py` relies on CPU-bound Pandas operations that block the Python Global Interpreter Lock (GIL), all simulations are offloaded to an `asyncio.ThreadPoolExecutor` to prevent the web server from freezing during complex runs.
- **Dynamic Subclassing**: Since the backtesting library expects strategy parameters to be defined as class attributes, the engine uses `type()` to dynamically generate a unique strategy class on-the-fly injected with the user's specific JSON configuration.

### 3. Dependencies & Imports
- **Data Manipulation**: `pandas`.
- **Simulation Engine**: `backtesting.Backtest`.
- **Internal**: `get_historical_data` (Cache), CRUD layer for saving results.

### 4. Key Components / Functions / Classes

#### `run_backtest(request: BacktestRunRequest)`
- **Purpose**: The master orchestrator.
- **Logic**:
  1. Fetches data via `get_historical_data`.
  2. Converts the `OHLCV` dataclasses into a Pandas DataFrame formatted specifically for `backtesting.py` (capitalized `Open`, `High`, etc.).
  3. Dynamically injects `strategy_config` into the strategy class.
  4. Dispatches the actual run to `_run_backtest_sync` in a background thread.
  5. Maps the raw Pandas Series output into the strict Pydantic schema (`BacktestStatistics`, `TradeRecord`).
  6. Generates a standalone Plotly/Bokeh HTML chart.
  7. Calls the DB stub to save the result.

#### `_run_backtest_sync(...)`
- **Purpose**: The synchronous payload executed inside the ThreadPool.
- **Logic**: 
  - Instantiates `Backtest()`.
  - Applies commission and slippage (combined).
  - Executes `.run()`.
  - Executes `.plot(filename=chart_path)` to dump the interactive HTML chart directly to the local disk.

#### `_persist_result_stub(...)`
- Saves the metrics and parameters into the PostgreSQL `BACKTESTS` table so the user can review them later.

### 5. Execution Flow / Logic
1. FastAPI Route receives the config JSON.
2. `run_backtest` fetches 10,000 bars from the cache.
3. It creates a dynamic class `DynamicStrategy(RSIStrategy, period=14)`.
4. It throws the DataFrame and Class into the thread pool.
5. `backtesting.py` steps through all 10,000 bars, generating 42 trades.
6. The thread returns the statistics array and the raw HTML string of the chart.
7. `run_backtest` parses the stats, saves it to the DB, and returns the massive JSON payload back to the frontend.
