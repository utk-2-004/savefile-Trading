# backtest_db.py

## ELI5 Summary
While `backtest.py` is for running *new* tests, this file is for looking at your *old* tests. It lets you ask the database for a list of your past experiments, look up the exact details of one specific experiment, or delete one if you don't want it anymore.

## Industry-Level Documentation

### 1. Overview
`app/api/v1/routes/backtest_db.py` handles the CRUD operations for the `backtests` table. It separates data retrieval concerns from the execution logic found in `backtest.py`.

### 2. Nomenclature & Structure
- **Model Validation**: Uses Pydantic `from_orm_row` and `model_validate` to map SQLAlchemy declarative models to JSON-serializable schemas securely.
- **Resource Ownership**: Strictly enforces that a user can only read or delete backtest records associated with their own `user_id`.

### 3. Dependencies & Imports
- **CRUD Helpers**: Imports from `app.crud.backtests`.
- **Database**: `get_db` async session generator.

### 4. Key Components / Functions / Classes

#### `GET /` (`list_backtests`)
- **Purpose**: Returns a paginated list of lightweight `BacktestListItemDB` objects (excluding heavy HTML strings).

#### `GET /{backtest_id}` (`get_one_backtest`)
- **Purpose**: Retrieves the full `BacktestDB` payload.
- **Migration Logic**: To support legacy data migrations, it first checks if `chart_html` is stored natively in the PostgreSQL row. If not, it attempts to read the HTML payload from the local disk cache and hydrates the response object.

#### `DELETE /{backtest_id}` (`delete_one_backtest`)
- **Purpose**: Removes the database record and attempts to clean up the associated `.html` file from the local disk.

### 5. Execution Flow / Logic
1. User clicks on a row in the frontend Backtests table.
2. Frontend requests `GET /api/v1/backtests/{id}`.
3. Router acquires a DB session and looks up the row.
4. If `row.user_id != user_id` (the authenticated token), it raises a 403 Forbidden.
5. If the HTML chart is on disk but not in the DB, it reads the file contents into memory.
6. It returns the complete JSON payload to the frontend.
