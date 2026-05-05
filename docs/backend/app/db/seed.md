# seed.py

## ELI5 Summary
When you install a video game, it comes with default characters already loaded. This file does the same thing for our trading strategies. Whenever the server starts, it checks the database. If the default strategies (like "RSI Divergence") aren't there, it adds them. If they are already there, it updates them.

## Industry-Level Documentation

### 1. Overview
`app/db/seed.py` is an initialization script that populates the `strategies` table with the platform's built-in algorithmic templates. It is designed to be idempotent and safe to run on every application boot.

### 2. Nomenclature & Structure
- **Idempotency**: Utilizes PostgreSQL's `INSERT ... ON CONFLICT DO UPDATE` (Upsert). If a strategy with the same `type_code` exists, it updates the schema and descriptions, ensuring the DB is always in sync with the codebase.
- **JSON Schema**: Embeds the exact configuration rules (min, max, defaults) required by the `backtesting.py` engine so the frontend knows what UI elements to render.

### 3. Dependencies & Imports
- **SQLAlchemy**: `pg_insert` (PostgreSQL dialect specific insert for conflict resolution).
- **Models**: `StrategyModel`.

### 4. Key Components / Functions / Classes

#### `_STRATEGIES` (Constant)
- A list of dictionaries containing the master definitions for:
  - `EMA_CROSSOVER`
  - `RSI_DIVERGENCE`
  - `BOLLINGER_BANDS`
  - `MACD_SIGNAL`
  - `COLOR` (A high-frequency testing strategy)
- Each dictionary contains a `parameter_schema` conforming to JSON Schema Draft 7 standards.

#### `seed_strategies(session)`
- **Purpose**: Executes the upsert logic.
- **Logic**: Iterates over `_STRATEGIES`. Builds an SQLAlchemy `stmt` using `pg_insert`. Uses `.on_conflict_do_update` using the unique index `type_code`. Executes the statement asynchronously.

### 5. Execution Flow / Logic
1. FastAPI `main.py` lifespan manager fires up.
2. It acquires a DB session and calls `await seed_strategies(session)`.
3. The script loops over the 5 built-in strategies.
4. If "EMA_CROSSOVER" doesn't exist, it inserts it.
5. If it does exist, it updates the description and JSON schema to ensure they match the latest codebase version.
6. Startup continues.
