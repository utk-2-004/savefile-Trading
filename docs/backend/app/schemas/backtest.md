# backtest.py (Schemas)

## ELI5 Summary
This file defines the exact rules for what information is allowed to be sent between the frontend and the backend when dealing with backtests. If the frontend tries to send a "fast_period" of 1 when the minimum is 2, this file immediately throws a red flag and stops the request.

## Industry-Level Documentation

### 1. Overview
`app/schemas/backtest.py` contains the Pydantic models mapping to the Backtesting domain. It strictly enforces data validation, type casting, and business logic constraints on incoming HTTP requests (`BacktestRunRequest`) and outgoing HTTP responses (`BacktestRunResponse`).

### 2. Nomenclature & Structure
- **Enums**: Heavily relies on `Enum` classes (e.g., `OrderSizeMode`, `CandleSource`, `TradingMarket`) to restrict string inputs to known, safe sets.
- **Field Constraints**: Utilizes Pydantic's `Field(ge=..., le=...)` to enforce mathematical boundaries on parameters (e.g., preventing negative slippage or >100% win rates).

### 3. Dependencies & Imports
- **Pydantic**: `BaseModel`, `Field`, `field_validator`, `model_validator`.
- **Standard Library**: `Enum`, `datetime`, `date`.

### 4. Key Components / Functions / Classes

#### Strategy Parameter Models (`EMACrossoverParams`, etc.)
- **Purpose**: Defines the specific required fields for individual trading algorithms.
- **Validation**: Uses `@model_validator(mode="after")` to enforce cross-field logic (e.g., ensuring `fast_period` is mathematically strictly less than `slow_period`).

#### `BacktestRunRequest`
- **Purpose**: The master schema for `POST /api/v1/backtest/run`.
- **Key Fields**:
  - `symbol`: Normalised to uppercase via `@field_validator`.
  - `trading_market`: Hardcoded strictly to `BINANCE` per SRS §1.2.
  - `order_size_mode`: Dictates whether trades use `PCT_EQUITY` or `FIXED_USDT`.
- **Validation**: Ensures `start_date` precedes `end_date`, and if `FIXED_USDT` is chosen, `order_size_usdt` cannot be null.

#### `BacktestStatistics` & `BacktestRunResponse`
- **Purpose**: The output contract representing the parsed results from the Performance Synthesizer. Guarantees the frontend always receives correctly typed data (floats, ints, formatted dates) to render the charts and tables without further manipulation.

### 5. Execution Flow / Logic
1. Frontend POSTs a JSON payload to `/api/v1/backtest/run`.
2. FastAPI passes the raw JSON to the `BacktestRunRequest` Pydantic model.
3. Pydantic coerces types (e.g., casting string dates to Python `date` objects).
4. Field validators run (e.g., upper-casing the symbol).
5. The model validator runs, checking cross-field logic.
6. If any check fails, FastAPI halts execution and returns a structured `422 Unprocessable Entity` JSON response detailing the exact field and error.
7. If successful, the validated Python object is passed into the route handler.
