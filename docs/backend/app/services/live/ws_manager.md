# ws_manager.py

## ELI5 Summary
This is the switchboard operator for live, real-time data. It holds onto all the open WebSockets connected to users' browsers. When a new Bitcoin price comes in from Binance, or when a user's bot makes a trade, this file knows exactly which browsers to push that specific alert to, ensuring the screen updates instantly without needing to refresh the page.

## Industry-Level Documentation

### 1. Overview
`app/services/live/ws_manager.py` implements the `LiveWebSocketManager` singleton. It tracks active client WebSocket connections and multiplexes high-frequency data (like Binance tickers) and private events (like order executions) to the correct connected frontends.

### 2. Nomenclature & Structure
- **Public vs. Private**: Clients are segregated into a global `_public_clients` pool (for market data) and a `_private_clients` dictionary keyed by `user_id` (for sensitive execution telemetry).
- **Concurrency Locks**: Set mutations (adding/removing websockets) are protected by an `asyncio.Lock()` to prevent race conditions when clients connect/disconnect concurrently across different event loop cycles.

### 3. Dependencies & Imports
- **FastAPI**: `WebSocket`.
- **Websockets**: `websockets.client.connect` (used to maintain the persistent upstream connection to Binance).

### 4. Key Components / Functions / Classes

#### Connection Management
- `connect_public(websocket)` / `connect_private(websocket, user_id)`: Accepts the HTTP upgrade request and registers the socket in memory.
- `disconnect(websocket, user_id)`: Safely removes the socket from the pools.

#### Message Publishing
- `publish_public(event, payload)`: Formats a JSON payload and broadcasts it to all connected users (used for `ticker` and `kline` data).
- `publish_private(user_id, event, payload)`: Formats a JSON payload and broadcasts it *only* to the sockets belonging to a specific `user_id` (used for `ORDER_FILLED`, `PANIC_POSITION_CLOSED`).
- `_broadcast(clients, message)`: The internal workhorse. If a `send_text` operation raises an exception (e.g., the user closed their laptop but TCP hasn't timed out), the socket is marked as `dead` and pruned from the state.

#### Binance Upstream Pipeline
- `start_market_streams()`: Bootstraps infinite background tasks that connect to `wss://data-stream.binance.vision`. It subscribes specifically to `btcusdt@ticker`, `@depth20`, and `@kline_1m`.
- `_pump_binance_stream()`: An infinite loop that consumes the raw Binance WS feed, parses the JSON, wraps it appropriately (e.g., encapsulating the ticker dict in an array to satisfy the frontend's table parser), and immediately calls `publish_public`. Includes automatic retry/reconnect logic if the Binance stream drops.

### 5. Execution Flow / Logic (Ticker Pump)
1. Application boots. `start_market_streams()` runs.
2. Server connects to Binance WebSockets as a client.
3. User opens the Live Trading dashboard. Browser connects to `/ws/market`.
4. Router passes the socket to `connect_public()`.
5. Binance pushes a new BTCUSDT price: `{"c": "65000.00", ...}`.
6. `_pump_binance_stream` receives the string, parses it, wraps it `[{"c": "65000.00"}]`.
7. Calls `publish_public("ticker", payload)`.
8. `ws_manager` loops through all public sockets and pushes the JSON.
9. React frontend receives the message and updates the DOM in real-time.
