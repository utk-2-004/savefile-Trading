# rate_limiter.py

## ELI5 Summary
This is the speed bump. If a user tries to run hundreds of heavy backtests per second to crash the server, this file stops them and says "Slow down, you can only do 10 per minute."

## Industry-Level Documentation

### 1. Overview
`app/core/rate_limiter.py` instantiates the global `slowapi` Limiter used to protect computationally expensive or publicly exposed endpoints from abuse and DoS attacks.

### 2. Nomenclature & Structure
- **Key Function**: The mechanism used to identify "who" is making the request.

### 3. Dependencies & Imports
- **SlowAPI**: `Limiter`, `get_remote_address`.
- **Config**: `settings.BACKTEST_RATE_LIMIT`.

### 4. Key Components / Functions / Classes

#### `_key_func`
- **Purpose**: Currently maps to `get_remote_address` (the user's IP address).
- **Future Integration**: The module includes a comment detailing that once JWT Auth is fully mature, this should be swapped to extract the `sub` (User ID) from the JWT to prevent IP-sharing constraints (e.g., users in the same office).

#### `limiter`
- **Purpose**: The singleton `Limiter` instance imported by `main.py` and attached to the FastAPI application.

#### `BACKTEST_LIMIT`
- **Purpose**: A formatted string (e.g., `"10/minute"`) injected directly into route decorators: `@limiter.limit(BACKTEST_LIMIT)`.

### 5. Execution Flow / Logic
1. The FastAPI app mounts the `SlowAPIMiddleware` using this `limiter`.
2. A client requests `POST /api/v1/backtest/run`.
3. The middleware checks the decorator, evaluates the IP address, and increments a counter in memory (or Redis).
4. If the counter exceeds 10 within a 60-second window, FastAPI throws an HTTP 429 Too Many Requests response before the route logic ever executes.
