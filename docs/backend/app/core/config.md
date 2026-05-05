# config.py

## ELI5 Summary
This is the master rulebook for the server. It reads the `.env` file (which contains all the secret passwords and URLs) and organizes them neatly so the rest of the app can easily read them without having to look at the raw files. It knows how many requests a user can make, where the database is, and how to talk to Binance.

## Industry-Level Documentation

### 1. Overview
`app/core/config.py` centralizes the application's configuration management using `pydantic-settings`. It defines the `Settings` schema, providing strict type validation and default values for all environment variables utilized across the FastAPI backend.

### 2. Nomenclature & Structure
- **Singleton Pattern**: Exposes a globally cached `settings` instance to prevent redundant `.env` parsing during runtime.
- **Categorization**: Groups configurations logically (App, Binance, Rate Limiting, Supabase, Database, Redis).

### 3. Dependencies & Imports
- **Pydantic**: `BaseSettings`, `SettingsConfigDict`, `field_validator`.

### 4. Key Components / Functions / Classes

#### `Settings` (class)
- **Purpose**: The Pydantic model defining the expected environment variables.
- **Key Fields**:
  - `BINANCE_TESTNET_BASE_URL` / `BINANCE_USE_TESTNET_FOR_HISTORY`: Controls whether backtesting uses live market data or the testnet sandbox.
  - `SUPABASE_*`: Auth integration variables.
  - `DATABASE_URL`: PostgreSQL connection string.
  - `REDIS_URL`: Connection string for idempotency and caching.
  - `BACKTEST_THREAD_POOL_SIZE`: Defines hardware utilization for vectorized backtesting calculations.

#### `_parse_cors(cls, v)`
- **Purpose**: A Pydantic `@field_validator`. If `CORS_ORIGINS` is provided as a JSON string in the `.env` file, it securely parses it into a Python list of strings.

#### `binance_history_base_url` (property)
- **Purpose**: A dynamic property that returns the correct Binance URL string based on the `BINANCE_USE_TESTNET_FOR_HISTORY` boolean toggle.

#### `get_settings()`
- **Purpose**: Wraps the instantiation of `Settings()` in an `@lru_cache(maxsize=1)`.

### 5. Execution Flow / Logic
1. When the FastAPI app boots, the `config.py` module is evaluated.
2. The `settings` object is instantiated via `get_settings()`.
3. Pydantic searches the local environment variables and the `.env` file.
4. It casts variables to their declared types (e.g., turning the string "10" into the integer `10` for `BACKTEST_RATE_LIMIT`).
5. Other modules import `settings` (e.g., `from app.core.config import settings`) and access properties safely with IDE auto-completion (e.g., `settings.DATABASE_URL`).
