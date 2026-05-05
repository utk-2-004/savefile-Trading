# db.py (Schemas)

## ELI5 Summary
This file is the translator between the database (which speaks SQL) and the API (which speaks JSON). When we pull a row out of the database, this file cleans it up and formats it so it's ready to be sent over the internet to your browser.

## Industry-Level Documentation

### 1. Overview
`app/schemas/db.py` defines the Pydantic schemas corresponding to the SQLAlchemy ORM models. They are primarily used as `response_model` types in FastAPI routes to filter and serialize database rows into JSON, ensuring sensitive columns (like internal IDs or unmasked API keys) are not accidentally leaked to the client.

### 2. Nomenclature & Structure
- **Naming Convention**: All models in this file are suffixed with `DB` (e.g., `BotDB`, `TradeLogDB`) to clearly differentiate them from HTTP request/response DTOs (e.g., `BotCreate`, `BotResponse`).
- **ORM Mode**: All models inherit a shared `_orm = ConfigDict(from_attributes=True)`, instructing Pydantic to read data using dot-notation (e.g., `row.id`) rather than expecting a Python dictionary.

### 3. Dependencies & Imports
- **Pydantic**: `BaseModel`, `ConfigDict`, `Field`.

### 4. Key Components / Functions / Classes

#### `StrategyDB`
- **Purpose**: Serializes rows from the `STRATEGIES` table.
- **Key Feature**: Passes the `parameter_schema` (a JSONB column in Postgres) through as a raw Python dictionary so it can be serialized directly into JSON for the frontend to render dynamic forms.

#### `BacktestDB`
- **Purpose**: Full representation of a historical backtest run.
- **Fields**: Includes the parsed `parameters` (dict) and `metrics` (dict). It exposes `chart_html` (an optional string) allowing the API to embed the Plotly chart directly in the JSON response if required.

#### `BacktestListItemDB`
- **Purpose**: A lightweight projection schema used for the Backtest listing page.
- **Logic**: Implements a custom `@classmethod def from_orm_row(cls, row)` which manually extracts specific scalar values (like `win_rate` and `total_return_pct`) out of the nested JSONB `metrics` dictionary so they can be sent as flat, top-level JSON fields to the frontend data tables.

### 5. Execution Flow / Logic
1. Route handler queries the database: `row = await get_backtest(session, id)`.
2. `row` is a SQLAlchemy object containing raw database columns.
3. The route returns `BacktestDB.model_validate(row)`.
4. Pydantic traverses the `row` attributes, casts dates to ISO-8601 strings, converts JSONB columns to dictionaries, and drops any ORM-specific metadata.
5. FastAPI serializes the resulting Pydantic model into a JSON HTTP response.
