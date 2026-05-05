# backtests.py (CRUD)

## ELI5 Summary
This file is the database librarian for backtests. It contains the exact SQL commands needed to insert a new backtest record into the database, fetch a list of your old backtests, or permanently delete one. 

## Industry-Level Documentation

### 1. Overview
`app/crud/backtests.py` provides the Data Access Layer (DAL) for the `BACKTESTS` PostgreSQL table. It isolates all SQLAlchemy `select`, `insert`, and `delete` logic from the API routers, promoting cleaner code and easier unit testing.

### 2. Nomenclature & Structure
- **Async Sessions**: Every function accepts an active `AsyncSession` object injected by the caller. This allows the caller (usually a FastAPI route) to manage transaction boundaries (commits/rollbacks) across multiple CRUD operations if needed.

### 3. Dependencies & Imports
- **SQLAlchemy**: `select`, `AsyncSession`.
- **Models**: `BacktestModel` from `app.db.models`.

### 4. Key Components / Functions / Classes

#### `create_backtest(...)`
- **Purpose**: Instantiates and persists a new `BacktestModel` row.
- **Logic**: Accepts destructured arguments representing the columns (JSON dictionaries for `parameters` and `metrics`). It calls `session.add(row)` and then `session.flush()`, which writes the row to the DB to generate the primary key UUID (`row.id`) without committing the transaction.

#### `get_backtest(session, backtest_id)`
- **Purpose**: Single-row retrieval using `scalar_one_or_none()`. Returns `None` if the UUID doesn't exist, delegating 404 handling to the router.

#### `list_backtests_for_user(session, user_id, limit, offset)`
- **Purpose**: Paginated retrieval of backtests owned by a specific user, ordered by `created_at DESC` (newest first).
- **Execution**: Uses `.scalars().all()` to return a clean list of ORM objects.

#### `delete_backtest(session, backtest_id, user_id)`
- **Purpose**: Removes a row from the database.
- **Security**: Includes an optional `user_id` guard parameter. If provided, the function verifies that the row belongs to the user before issuing the `session.delete(row)` command, preventing Insecure Direct Object Reference (IDOR) vulnerabilities at the database query level.

### 5. Execution Flow / Logic
1. The `POST /run` route generates a massive dictionary of statistics.
2. It calls `await create_backtest(session, parameters=req, metrics=stats, ...)`.
3. The CRUD function maps the kwargs to the `BacktestModel` kwargs.
4. `session.flush()` triggers an `INSERT INTO backtests (...)` SQL statement.
5. The database returns the newly generated UUID.
6. The CRUD function returns the ORM object to the router.
7. The router later calls `session.commit()` to finalize the transaction.
