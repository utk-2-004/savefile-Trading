# engine.py

## ELI5 Summary
This is the ultimate execution room. Whether you click "Buy" manually, or an automated bot decides to trade, everything goes through here. It handles three things: 
1) Fake money simulation (Paper Trading).
2) Real money trading with no human input (Autonomous).
3) Real money trading that pauses and sends you an email asking "Are you sure?" before spending your money (Approval Mode).

## Industry-Level Documentation

### 1. Overview
`app/modules/live_trading/engine.py` is the execution orchestrator for all real-time order placement. It handles routing orders to the correct execution mode, manages local DB state changes (Orders, Positions), handles the expiration of pending approvals, and pushes WS notifications.

### 2. Nomenclature & Structure
- **Execution Modes**: `PAPER` (Sandbox DB simulation), `LIVE` (Real Binance Exchange).
- **Autonomy**: If a bot is marked `requires_permission`, trades halt in a `PENDING_APPROVAL` state, fire an email, and expire after 60 seconds if not clicked.
- **Async Threading**: Email dispatch via SMTP is offloaded to `asyncio.to_thread` to prevent blocking the high-frequency trading engine.

### 3. Dependencies & Imports
- **ccxt**: To execute live trades.
- **Database**: Models (`OrderModel`, `PositionModel`), `get_db`.
- **WS Manager**: `live_ws_manager` for real-time frontend UI updates.
- **Email**: `send_trade_email`.

### 4. Key Components / Functions / Classes

#### `process_bot_signal(...)`
- **Purpose**: The main router.
- **Logic**: Inspects the `execution_mode` and the `bot.requires_permission` flag. Dispatches to one of three internal handlers: `_execute_paper`, `_execute_live_autonomous`, or `_queue_for_approval`.

#### `_execute_paper(...)`
- Simulates a trade. Fetches the current live price via a public CCXT call, inserts an `OrderModel` with status `FILLED`, and creates/updates a `PositionModel`.

#### `_execute_live_autonomous(...)`
- Decrypts the user's Binance API keys. Connects to the mainnet. Uses `exchange.amount_to_precision` to ensure the quantity passes Binance's strict lot-size filters. Fires a `create_market_order`. Logs the exact `executed_price` returned by Binance into the DB. Sends a success email.

#### `_queue_for_approval(...)`
- Inserts an `OrderModel` with status `PENDING_APPROVAL` and sets `expires_at` to `now + 60s`. Sends an email containing a deep link to the React frontend (`/live?approve_order={id}`).

#### `approve_order(...)`
- Hit by the frontend when the user clicks the email link. It acquires a row lock (`with_for_update`), ensures the order hasn't expired, executes the trade on Binance, updates the status to `FILLED`, and pushes a WS event.

#### `expire_pending_orders_task()`
- An infinite background loop. Runs every 5 seconds. Finds any `PENDING_APPROVAL` orders where `expires_at < now`, marks them as `EXPIRED`, and notifies the frontend. Includes resilience against missing tables during Alembic migrations.

### 5. Execution Flow / Logic (Approval Mode)
1. RSI Bot Engine says "BUY 1 BTC". Calls `process_bot_signal`.
2. Engine sees `requires_permission = True`.
3. Calls `_queue_for_approval`. DB updated. Email sent.
4. 30 seconds later, user clicks link on phone.
5. API hits `/approve`.
6. `approve_order` locks the row, executes the trade on Binance, marks as `FILLED`.
7. `live_ws_manager` pushes `ORDER_APPROVED` to the dashboard.
