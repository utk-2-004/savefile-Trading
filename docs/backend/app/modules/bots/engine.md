# engine.py

## ELI5 Summary
This is the brain of your automated trading bots. When you click "Start Bot", this file launches an infinite loop in the background. Every 20 seconds, it wakes up, fetches the latest 50 minutes of Bitcoin data, does all the math for your chosen strategy (like RSI or MACD), and if the math says "Buy", it automatically pushes the button for you.

## Industry-Level Documentation

### 1. Overview
`app/modules/bots/engine.py` contains the core execution loop for live autonomous trading bots. It manages the lifecycle of running tasks in memory, evaluates strategy conditions in real-time, and dispatches trades.

### 2. Nomenclature & Structure
- **Infinite Loop**: `_bot_trading_loop` runs as an `asyncio.Task`. It loops continuously, sleeping for 20 seconds between evaluations, ensuring non-blocking execution alongside the web server.
- **Task Registry**: `_ACTIVE_BOT_TASKS` is a global dictionary that holds references to running tasks, allowing the `pause_bot` and `stop_bot` functions to securely cancel them via `task.cancel()`.
- **Telemetry**: Relies heavily on `_publish` to push Redis pub/sub events back to the frontend's Server-Sent Events (SSE) stream, so the user sees live logs without polling.

### 3. Dependencies & Imports
- **Math/Data**: `pandas`, `numpy`.
- **Database**: `get_db`, `BotModel`, `StrategyModel`.
- **Trading/Live**: `get_binance_testnet_client`, `live_trading_engine`.

### 4. Key Components / Functions / Classes

#### Strategy Math Functions
- Lightweight, localized Pandas implementations of core indicators: `calculate_rsi`, `calculate_ema`, `calculate_bollinger_bands`, `calculate_macd`.

#### `_bot_trading_loop(bot_id, user_id)`
- **Purpose**: The main evaluation routine.
- **Logic**:
  1. Pulls the latest bot state from the DB (handling cases where the user modified parameters mid-run).
  2. If the bot is no longer `RUNNING` (e.g., deleted), breaks the loop.
  3. Uses an anonymous CCXT client to fetch the last 50 1-minute candles for the symbol.
  4. Parses the candles into a Pandas DataFrame.
  5. Branches logic based on `strategy_code` (e.g., `RSI_DIVERGENCE`, `EMA_CROSSOVER`).
  6. Computes the indicators.
  7. If conditions for a BUY or SELL are met (e.g., MACD bullish cross) AND the bot is currently `FLAT` or `LONG`, it calls `execute_trade`.
  8. Sleeps for 20 seconds and repeats.

#### `execute_trade(...)`
- **Purpose**: Dispatches the trade to the exchange.
- **Logic**:
  - Checks if the bot is in `TESTNET` or `MAINNET`.
  - If `TESTNET`: Uses the user's decrypted Binance Testnet API keys to execute a live market order on `testnet.binance.vision`. If keys are missing, falls back to `PAPER` simulation via the `live_trading_engine`. Records the result in `PaperTradeLedgerModel`.
  - If `MAINNET`: Forwards the request to `live_trading_engine.process_bot_signal`.

#### Lifecycle Managers (`start_bot`, `pause_bot`, `stop_bot`, `dispatch`)
- Functions designed to be called by FastAPI `BackgroundTasks`. They manage the addition and removal of tasks from `_ACTIVE_BOT_TASKS`.

### 5. Execution Flow / Logic
1. User clicks "Start Bot" in the UI. Route marks DB status as `RUNNING` and calls `dispatch("RUNNING")`.
2. Engine creates the `_bot_trading_loop` task.
3. Every 20s, it checks prices.
4. On iteration 45, the fast EMA crosses the slow EMA.
5. Loop calls `execute_trade(bot_id, "BUY")`.
6. Trade hits Binance Testnet.
7. Engine publishes a `SUCCESS` event to Redis.
8. Frontend toast notification pops up: "Trade executed: BUY BTCUSDT".
