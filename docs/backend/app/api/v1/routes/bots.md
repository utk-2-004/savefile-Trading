# bots.py

## ELI5 Summary
This is the bot manager. It's the file you talk to when you want to see all your active bots, spawn a brand new bot, or tell an existing bot to take a break. It also handles a special live connection that pushes alerts directly to your screen if a bot does something important.

## Industry-Level Documentation

### 1. Overview
`app/api/v1/routes/bots.py` provides the comprehensive interface for Bot lifecycle management. It manages database persistence, state transitions, background task dispatching, and SSE (Server-Sent Events) telemetry streaming.

### 2. Nomenclature & Structure
- **Composite Entities**: A "Bot" in the frontend is represented by two joined DB tables: `BotModel` (static config) and `BotStateModel` (dynamic PnL/position tracking).
- **Idempotency**: Creation and mutation endpoints are wrapped in `IdempotencyContext` to prevent double-spawning on network retries.

### 3. Dependencies & Imports
- **FastAPI**: `BackgroundTasks`, `StreamingResponse`.
- **Redis**: For Pub/Sub messaging backing the SSE stream.
- **Engine**: `engine_dispatch` (kicks off the actual trading loop).

### 4. Key Components / Functions / Classes

#### `_to_response(bot: BotModel) -> BotResponse`
- **Purpose**: A serializer that flattens the `BotModel` and its `state` relation into the exact JSON contract expected by the frontend. It calculates total PnL by summing realized and unrealized fields, and normalizes specific statuses like `PAUSED_LIMIT_REACHED` down to `PAUSED`.

#### `POST /` (`create_bot`)
- **Purpose**: Spawns a new bot.
- **Logic**:
  1. Opens a DB transaction.
  2. Creates the `BotModel` row. Flushes to generate the UUID.
  3. Creates the empty `BotStateModel` row attached to that UUID.
  4. Commits the transaction.
  5. Schedules `engine_dispatch(bot_id, "RUNNING", user_id)` on FastAPI's `BackgroundTasks` queue so the HTTP response isn't blocked by the engine boot process.

#### `PUT /{bot_id}/state` (`update_bot_state`)
- **Purpose**: Safely transitions a bot's lifecycle state.
- **Guards**: Hard-rejects attempts to modify a `STOPPED` bot (terminal state). Ignores redundant transitions (e.g., pausing a paused bot).

#### `GET /events` (`bot_events`)
- **Purpose**: A long-lived Server-Sent Events endpoint.
- **Logic**: Uses `redis.pubsub()` to subscribe to a user-specific channel. It yields events (like trade executions or circuit breakers) as they arrive from the engine, plus a periodic heartbeat every 15s to keep the proxy/browser connection alive.

### 5. Execution Flow / Logic (SSE)
1. Frontend establishes an `EventSource` connection to `/events?token=123`.
2. Router decodes the token, extracts `user_id`.
3. Opens a Redis Pub/Sub subscription to `channel:user_id`.
4. Enters an infinite `while True` loop.
5. If the engine publishes an order fill to Redis, this loop catches it via `get_message()`.
6. Yields `data: {"type": "SUCCESS", ...}\n\n` to the browser.
7. Connection stays open until the browser closes the tab or the network drops.
