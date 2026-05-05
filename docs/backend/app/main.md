# main.py

## ELI5 Summary
This is the starting engine of the entire backend. Just like turning the ignition key in a car, this file wakes up the server, connects to the database, starts all the background robots (like the one that checks prices every 5 seconds), and tells the web server how to handle incoming requests from users.

## Industry-Level Documentation

### 1. Overview
`app/main.py` is the primary entry point and application factory for the FastAPI backend. It wires together all core platform modules, configures middleware (CORS, Rate Limiting), establishes global exception handlers, and manages the asynchronous lifespan context.

### 2. Nomenclature & Structure
- **Lifespan Manager**: Uses FastAPI's modern `@asynccontextmanager` for startup and shutdown routines, replacing the deprecated `@app.on_event` hooks.
- **Dependency Injection**: Wires global dependencies at the app level.

### 3. Dependencies & Imports
- **FastAPI**: Core framework.
- **SlowAPI**: For rate limiting.
- **Internal Modules**: Database seeding (`seed_strategies`), background tasks (`portfolio_snapshot_task`, `expire_pending_orders_task`), WebSockets (`live_ws_manager`), and API routers (`api_router`).

### 4. Key Components / Functions / Classes

#### `lifespan(app: FastAPI)`
- **Startup Phase**:
  1. Opens a DB session and calls `seed_strategies()` to ensure all built-in algorithmic templates exist in the database.
  2. Spawns the `portfolio_snapshot_task` (runs at 00:00 UTC).
  3. Spawns the `expire_pending_orders_task` (runs every 5s).
  4. Calls `live_ws_manager.start_market_streams()` to connect to the Binance WebSocket stream.
  5. Wraps `run_startup_reconciliation()` in a 30s timeout. This guarantees that if Binance is offline, the backend still boots and accepts HTTP traffic.
- **Shutdown Phase**:
  1. Cancels all `asyncio.Task` background loops cleanly.
  2. Unsubscribes from Binance WebSockets.
  3. Closes the Redis connection pool.

#### `create_app()`
- **Purpose**: Application factory pattern.
- **Middleware configuration**:
  - `SlowAPIMiddleware` for DDOS protection.
  - `CORSMiddleware` using `settings.CORS_ORIGINS`.
- **Exception Handlers**:
  - `_CachedResponse` exception handler intercepts requests flagged as duplicates by the `IdempotencyContext` dependency, instantly returning the cached JSON response without touching the router.
- **Routing**: Mounts the master `api_router` to the `/api/v1` prefix.

### 5. Execution Flow / Logic
1. Uvicorn executes `app = create_app()`.
2. Middleware and routers are attached.
3. Server binds to the port and `lifespan` startup begins.
4. DB is seeded, background loops spawn, reconciliation runs.
5. `yield` pauses lifespan; FastAPI is now serving traffic.
6. When SIGINT (Ctrl+C) is caught, execution resumes after `yield` to gracefully terminate tasks and sockets.
