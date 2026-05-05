# session.py

## ELI5 Summary
This is the connection manager between the app and the PostgreSQL database. Think of it like a librarian. Whenever a part of the app needs to save or read data, it asks this file for a "library card" (a session). When it's done, it hands the card back so someone else can use it.

## Industry-Level Documentation

### 1. Overview
`app/db/session.py` provides the asynchronous SQLAlchemy engine and session factory. It implements a connection pool and provides an `asynccontextmanager` dependency for injecting isolated database transactions into FastAPI route handlers.

### 2. Nomenclature & Structure
- **Graceful Degradation**: If `DATABASE_URL` is omitted from the environment variables, the engine silently resolves to `None`. This allows frontend developers to boot the backend for UI work without needing a full PostgreSQL Docker stack running locally.
- **Context Manager**: Enforces strict `commit()` on success and `rollback()` on exceptions.

### 3. Dependencies & Imports
- **SQLAlchemy**: `create_async_engine`, `async_sessionmaker`.

### 4. Key Components / Functions / Classes

#### `_build_engine()`
- **Purpose**: Initializes the `AsyncEngine`.
- **Configuration**:
  - `pool_pre_ping=True`: Ensures the connection is alive before leasing it, preventing "MySQL has gone away" style drops.
  - `pool_size=5` / `max_overflow=10`: Tunes the connection pool for typical async web server concurrency.

#### `get_db()` (Async Generator)
- **Purpose**: The primary dependency injected into routes (`Depends(get_db)`).
- **Logic**:
  1. Yields an `AsyncSession` from the factory.
  2. The route executes its logic (e.g., creating a bot).
  3. If the route finishes cleanly, it calls `await session.commit()`.
  4. If the route throws an exception, it catches it, calls `await session.rollback()`, and re-raises the exception for the global error handler.

### 5. Execution Flow / Logic
1. Request hits `POST /api/v1/bots`.
2. FastAPI dependency resolver calls `get_db()`.
3. `get_db` checks the engine, pulls a connection from the pool, and yields `session`.
4. The router uses `session` to insert a row.
5. The router returns `200 OK`.
6. `get_db` resumes execution, commits the transaction, and returns the connection to the pool.
