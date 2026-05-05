# Algo Kaisen Test Suite Architecture & Documentation

This document serves as a comprehensive guide for human developers and AI agents to understand the testing architecture, strategies, and implementation details for the **Automated Trading Strategy Development (Algo Kaisen)** platform.

## 1. Overview & Philosophy

The test suite is designed to ensure the reliability of both the FastAPI backend and the React frontend. It follows a modular structure that mirrors the application's architecture. 

**Key Testing Principles:**
- **Isolation:** Tests use extensive mocking (e.g., database sessions, Redis, external APIs) to ensure they test pure logic without requiring external services to be running.
- **Speed:** By using an isolated `dummy_app` and `AsyncMock` objects for the database and Redis, the backend test suite executes rapidly.
- **Coverage:** Tests cover schema validation, core infrastructure (auth, rate limiting, idempotency), database CRUD logic, external service integration, complex engine algorithms (backtesting), and API route handling.
- **Frontend Readiness:** The frontend includes a Vitest and React Testing Library setup to validate UI components in isolation.

---

## 2. Directory Structure

```text
tests/
├── __init__.py
├── conftest.py                     # Shared global fixtures and dummy FastAPI app
├── README.md                       # This documentation file
├── backend/                        # Backend test suite (Pytest)
│   ├── __init__.py
│   ├── core/                       # Core infrastructure tests
│   │   ├── test_auth.py
│   │   ├── test_config.py
│   │   ├── test_idempotency.py
│   │   ├── test_rate_limiter.py
│   │   └── test_redis.py
│   ├── crud/                       # Database interaction tests
│   │   ├── test_backtests.py
│   │   └── test_strategies.py
│   ├── services/                   # External API service tests
│   │   └── test_market_data.py
│   ├── test_backtest.py            # Comprehensive Backtest Engine tests
│   └── test_bots.py                # Bot management API tests
└── frontend/                       # Frontend test suite (Vitest)
    ├── __init__.py
    └── MetricCard.test.jsx         # React component unit test
```

---

## 3. Global Fixtures (`tests/conftest.py`)

The `conftest.py` file is the backbone of the backend test suite. It provides reusable fixtures injected into tests via Pytest.

### `dummy_app` & `client`
Instead of booting the entire FastAPI application (which attempts to connect to a real PostgreSQL database and Redis instance), the test suite uses a lightweight `dummy_app`. This `dummy_app` perfectly mirrors the exact endpoints needed by isolated unit tests, preventing dependency loading errors while allowing the validation of basic route structures.

### `mock_redis`
An `AsyncMock` fixture simulating `redis.asyncio.Redis`. It mocks methods like `get`, `set`, `delete`, and `pubsub`, ensuring idempotency and caching logic can be tested without a live Redis server.

### `mock_db_session`
An `AsyncMock` fixture simulating an SQLAlchemy `AsyncSession`. It deeply mocks `execute`, `scalars`, `scalar_one_or_none`, `commit`, `flush`, and context manager methods (`__aenter__`, `__aexit__`). This allows CRUD modules to be tested by verifying that correct SQLAlchemy queries were constructed and executed, without touching a database.

---

## 4. Backend Tests Breakdown

### 4.1. Core Infrastructure (`tests/backend/core/`)
- **`test_auth.py`**: Validates the JWT decoding logic. It tests how the application handles invalid tokens and verifies the caching behavior (`lru_cache`) of the JWKS client used for Supabase integration.
- **`test_config.py`**: Ensures the `Settings` class is properly initialized from environment variables and validates logic-based properties (like resolving the Binance URL based on the `BINANCE_USE_TESTNET_FOR_HISTORY` flag).
- **`test_idempotency.py`**: Tests the idempotency dependency. It verifies that requests without an `Idempotency-Key` header pass through harmlessly, and that invalid UUIDs trigger a `400 Bad Request`.
- **`test_rate_limiter.py`**: Verifies the `slowapi` instance initialization and its client IP extraction logic (`key_func`).
- **`test_redis.py`**: A sanity check ensuring that the `mock_redis` fixture correctly intercepts `GET` and `SET` operations.

### 4.2. Database Operations (`tests/backend/crud/`)
- **`test_backtests.py`**: Tests the read logic for backtests. Specifically tests edge cases where a backtest ID is not found (returning `None`) and when fetching lists for users yields empty lists.
- **`test_strategies.py`**: Validates that strategy lookups correctly parse the queries and interact with the `mock_db_session`.

### 4.3. External Services (`tests/backend/services/`)
- **`test_market_data.py`**: Focuses on the `BinanceMarketData` integration. Uses `mocker.patch` on `httpx.AsyncClient.get` to simulate Binance API responses (e.g., simulating a 404 response to test the `validate_symbol` failure path).

### 4.4. Backtesting Engine (`tests/backend/test_backtest.py`)
This is the most comprehensive test file, specifically targeting **Module 2 (Backtesting Engine)**. It is divided into several test classes:
- **`TestBacktestSchemas`**: Deeply validates the `BacktestRunRequest` Pydantic model. It tests auto-uppercasing of symbols, date range validation (start < end), strict market enums (Binance only), and conditional validation (e.g., requiring a USDT amount if `FIXED_USDT` mode is chosen).
- **Strategy Schema Tests**: Individual classes (e.g., `TestEMACrossoverParams`) validate the parameters for specific trading strategies (ensuring periods, thresholds, and bounds are mathematically sound).
- **`TestStrategyRegistry`**: Validates the dynamic loading of strategies using the registry pattern.
- **Strategy Class Tests**: Tests the concrete strategy implementations (e.g., `EMACrossoverStrategy`, `RSIDivergenceStrategy`) inheriting from `backtesting.py`. It verifies minimum bar requirements and display names.
- **`TestEngineHelpers`**: Validates pure functions like data frame transformations (`_bars_to_dataframe`), ensuring correct timestamp parsing and `NaN` handling.
- **`TestBacktestEngine`**: Integration-level tests for the orchestrator function (`run_backtest`). It uses `patch` to mock `get_historical_data` and database persistence, simulating both success paths and error paths (e.g., insufficient historical data).
- **`TestBacktestAPIEndpoints`**: Tests the FastAPI routes against the Pydantic schemas to verify HTTP status codes (e.g., 422 Unprocessable Entity for bad payloads).

### 4.5. Bot Engine & API (`tests/backend/test_bots.py`)
- Tests the bot management endpoints. Currently focuses on internal helpers like `_to_response`, verifying that complex internal database states (like `PAUSED_LIMIT_REACHED`) are properly normalized to frontend-friendly states (`PAUSED`).

---

## 5. Frontend Tests Breakdown

The frontend utilizes **Vitest** for fast execution and **React Testing Library** for DOM interaction.

### 5.1. Component Tests (`tests/frontend/MetricCard.test.jsx`)
- Demonstrates standard component testing. It mounts the `MetricCard` component in an isolated JSDOM environment.
- Asserts that props (labels and values) are correctly rendered into the DOM.
- Asserts that conditional rendering logic (e.g., trend colors based on "up" or "down" strings) correctly mounts the respective DOM elements.

---

## 6. Execution Guide

### Backend Tests
Navigate to the `backend` directory and execute Pytest. The suite is configured to look in the root `tests/` directory.

```powershell
cd backend
pip install pytest pytest-asyncio httpx
pytest ../tests/backend/ -v
```

### Frontend Tests
Navigate to the `frontend` directory and execute the Vitest suite via npm.

```powershell
cd frontend
npm install
npm test
```

---

## Notes for AI Agents
- **Pathing:** When executing Python tests, the `sys.path` is explicitly modified at the top of the test files to include the `backend` directory. This ensures absolute imports (e.g., `from app.core.config import settings`) resolve correctly regardless of where `pytest` is invoked from.
- **Async Execution:** FastAPI route handlers and database operations are almost entirely asynchronous. The test suite utilizes `@pytest.mark.asyncio` heavily to `await` these functions within the test event loop.
- **Extensibility:** If a new Strategy is added to the backend, an AI should:
  1. Add schema tests in `test_backtest.py` -> `Test[NewStrategy]Params`.
  2. Add class tests in `test_backtest.py` -> `Test[NewStrategy]Strategy`.
  3. Ensure it is registered in the dummy API route in `conftest.py`.
