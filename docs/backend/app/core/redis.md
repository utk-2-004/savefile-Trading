# redis.py

## ELI5 Summary
This is the app's scratchpad memory. Instead of saving temporary things (like "did I just process this request?") to the permanent hard drive database, it saves them in a super-fast, temporary memory bank called Redis.

## Industry-Level Documentation

### 1. Overview
`app/core/redis.py` provides a globally accessible, asynchronous Redis client wrapper using `redis.asyncio`. It is designed with robust fallback mechanisms to allow the FastAPI application to boot and run (with degraded performance/safety) even if the Redis server is unavailable.

### 2. Nomenclature & Structure
- **Singleton Client**: Maintains a single module-level `_client` variable.
- **Lazy Initialization**: The client is not instantiated until the first time `get_redis()` is called, preventing boot crashes if the network is slow.

### 3. Dependencies & Imports
- **Redis**: `redis.asyncio` (formerly `aioredis`).
- **Config**: `settings.REDIS_URL`.

### 4. Key Components / Functions / Classes

#### `_build_client()`
- **Purpose**: Internal factory function. It checks if the `redis` pip package is installed and if `REDIS_URL` is populated in the `.env` file. If both are true, it opens the connection pool. If not, it logs a warning and returns `None`.

#### `get_redis()`
- **Purpose**: The public accessor. Implements the Singleton pattern. Returns either the `aioredis.Redis` connection pool or `None`.

#### `close_redis()`
- **Purpose**: Graceful shutdown hook. Intended to be called in the FastAPI `lifespan` teardown event to close all open socket connections to the Redis server.

### 5. Execution Flow / Logic
1. Another module (like `idempotency.py`) imports and calls `get_redis()`.
2. `get_redis()` checks if `_client` exists.
3. If not, it reads the URL, connects to Redis, stores the connection in `_client`, and returns it.
4. If the developer didn't set `REDIS_URL`, it returns `None`, and the calling module handles the fallback logic.
