# models.py

## ELI5 Summary
This file is the blueprint for our entire database. It tells the computer exactly what columns each table needs to have. For example, it says the "Bots" table must have a name, a strategy, and a status. This file ensures that the code and the database always speak the exact same language.

## Industry-Level Documentation

### 1. Overview
`app/db/models.py` defines the declarative SQLAlchemy ORM models for the entire platform. It strictly mirrors the entity-relationship constraints defined in the project architecture diagrams.

### 2. Nomenclature & Structure
- **Declarative Base**: Inherits from SQLAlchemy 2.0 `DeclarativeBase` for type-hinted mapped columns.
- **UUIDs**: All primary keys utilize UUIDv4, defaulting to Python's `uuid.uuid4` for insertion.
- **Timestamp Tracking**: Every relevant table includes `created_at` and `updated_at` columns, utilizing PostgreSQL's `func.now()` for native database-level timestamp generation.

### 3. Dependencies & Imports
- **SQLAlchemy**: Extensive use of `Mapped`, `mapped_column`, `ForeignKey`, `relationship`, and PostgreSQL specific dialects (`JSONB`, `TIMESTAMP`, `UUID`).

### 4. Key Models & Relationships

#### `UserModel`
- The root entity, mirroring `auth.users` from Supabase to enforce referential integrity within the public schema.
- **Relationships**: Owns api_credentials, bots, trade_logs, backtests, orders, and positions.

#### `BotModel` & `BotStateModel`
- **BotModel**: Stores static configuration (strategy, limits, pairs).
- **BotStateModel**: Stores high-frequency mutable data (current position, PnL). Enforces a strict 1-to-1 relationship with `BotModel` where `bot_id` acts as both the PK and FK. This separation prevents row-lock contention on static config when the engine rapidly updates PnL.

#### `StrategyModel`
- Defines the available algorithmic strategies.
- **Parameter Schema**: Crucially, utilizes a `JSONB` column to store the JSON Schema of required strategy inputs. This allows the frontend React application to dynamically render configuration forms without hardcoding fields.

#### `BacktestModel`
- Stores results of offline simulations.
- **Metrics**: Uses `JSONB` to store scalar metrics (win rate, drawdown).
- **Result File URL**: Uses Supabase Storage pointers for the massive equity curve JSON blobs to prevent database bloat.

### 5. Execution Flow / Logic
These models are not executed directly. They are instantiated by CRUD operations and queried by the `Session`. When Alembic generates migrations, it reflects directly off these classes to build the SQL DDL.
