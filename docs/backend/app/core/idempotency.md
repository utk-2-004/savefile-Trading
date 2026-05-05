# idempotency.py

## ELI5 Summary
Imagine you hit the "Buy" button on your phone, but your internet drops. You press it again. This file ensures you don't accidentally buy *twice*. It remembers your specific phone request for 24 hours. If it sees the same request again, it stops it and just hands you back the receipt from the first successful purchase.

## Industry-Level Documentation

### 1. Overview
`app/core/idempotency.py` provides a robust idempotency layer implemented as a FastAPI Dependency. It prevents duplicate execution of mutating endpoints (POST/PUT/DELETE) during client-side network retries by caching HTTP responses in Redis.

### 2. Nomenclature & Structure
- **Idempotency-Key**: A UUID v4 string provided by the client in the HTTP headers.
- **Graceful Degradation**: The system is designed to silently no-op and allow normal execution if the Redis server is unreachable or unconfigured.

### 3. Dependencies & Imports
- **FastAPI**: `Header`, `Depends`, `HTTPException`, `Request`, `JSONResponse`.
- **Redis**: `get_redis` from `app.core.redis`.

### 4. Key Components / Functions / Classes

#### `IdempotencyContext` (dataclass)
- **Purpose**: A context object injected into the route handler. It provides the `await ctx.store(body, status_code)` method, allowing the route to dictate exactly what payload gets cached after successful execution.

#### `idempotency_dep()`
- **Purpose**: The FastAPI dependency.
- **Logic**:
  1. Extracts the `Idempotency-Key` header. If absent, returns an empty context (no-op).
  2. Validates the key is a UUID v4 via Regex.
  3. Queries Redis for `idempotency:<uuid>`.
  4. **Cache Miss**: Returns an active `IdempotencyContext`, allowing the route to execute.
  5. **Cache Hit**: Deserializes the cached JSON, constructs a `JSONResponse` with a 200 OK status (and an `X-Idempotency-Replayed: true` header), and raises an internal `_CachedResponse` exception to short-circuit the route execution entirely.

#### `_CachedResponse(Exception)`
- **Purpose**: A sentinel exception. FastAPI natively executes dependencies before route bodies. The only way a dependency can halt the execution of the route body and return a successful payload is by raising a custom exception, which is then caught by a global exception handler defined in `main.py`.

### 5. Execution Flow / Logic
1. **First Request**: Client sends `POST /bots` with `Idempotency-Key: 123`.
2. `idempotency_dep` checks Redis, finds nothing. Returns `ctx`.
3. Route executes, creates the bot in PostgreSQL.
4. Route calls `await ctx.store(response_dict, 201)`.
5. Context saves `{ "status_code": 201, "body": response_dict }` to Redis with a 24hr TTL.
6. **Retry Request**: Client loses connection, resends `POST /bots` with `Idempotency-Key: 123`.
7. `idempotency_dep` checks Redis, finds the JSON.
8. Dependency raises `_CachedResponse` containing the original `response_dict` but sets the HTTP status to `200 OK`.
9. The route body *does not run*. The duplicate DB insertion is prevented.
