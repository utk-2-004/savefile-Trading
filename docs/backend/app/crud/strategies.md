# strategies.py (CRUD)

## ELI5 Summary
This is the database librarian for your trading strategies. Since strategies are pre-built by the developers (you can't "create" or "delete" them through the app), this file only knows how to *read* them from the database to show them in the UI.

## Industry-Level Documentation

### 1. Overview
`app/crud/strategies.py` provides read-only Data Access Layer (DAL) operations for the `STRATEGIES` PostgreSQL table. Because strategy definitions are immutable at runtime (they are seeded during application startup), this module contains no insert, update, or delete logic.

### 2. Nomenclature & Structure
- **Read-Only**: Exposes only `get_*` and `list_*` methods.

### 3. Dependencies & Imports
- **SQLAlchemy**: `select`, `AsyncSession`.
- **Models**: `StrategyModel` from `app.db.models`.

### 4. Key Components / Functions / Classes

#### `get_strategy_by_type_code(session, type_code)`
- **Purpose**: Retrieves a strategy row by its human-readable identifier (e.g., `"EMA_CROSSOVER"`).
- **Logic**: Forces `type_code.upper()` to ensure case-insensitive matching against the database constraint.

#### `get_strategy_by_id(session, strategy_id)`
- **Purpose**: Retrieves a strategy row by its primary key UUID. Used primarily during Bot creation to validate that the requested strategy ID exists in the system.

#### `list_strategies(session)`
- **Purpose**: Retrieves all available strategies.
- **Sorting**: Enforces an alphabetical order (`order_by(StrategyModel.name)`) to ensure the frontend dropdown menus and Strategy Hub cards are rendered consistently.

### 5. Execution Flow / Logic
1. The frontend requests the catalogue of available strategies.
2. The router calls `await list_strategies(session)`.
3. SQLAlchemy translates this to `SELECT * FROM strategies ORDER BY name ASC;`.
4. The async DB driver executes the query and returns the rows.
5. The CRUD function extracts the ORM objects via `.scalars().all()` and returns a Python list to the router.
