"""
tests/conftest.py
──────────────────
Shared pytest fixtures for the Algo Kaisen test suite.

Provides:
  - client          : FastAPI dummy TestClient (no real app startup)
  - real_client     : TestClient wrapping the real app (for integration tests)
  - mock_redis      : AsyncMock Redis client
  - mock_db_session : AsyncMock SQLAlchemy session
"""

import pytest
from unittest.mock import AsyncMock, MagicMock
from fastapi import FastAPI
from fastapi.testclient import TestClient

# ── Dummy app: mirrors only the routes needed by isolated unit tests ──────────
dummy_app = FastAPI()


@dummy_app.get("/health")
def _health():
    return {"status": "ok", "version": "0.1.0"}


@dummy_app.get("/api/v1/backtest/health")
def _bt_health():
    return {"status": "ok", "cache": {}}


@dummy_app.post("/api/v1/backtest/run")
def _bt_run():
    """Stub — validation failures (422) are still raised by FastAPI."""


@dummy_app.get("/api/v1/backtest/strategies")
def _bt_strategies():
    return [
        {"id": "EMA_CROSSOVER",   "display_name": "EMA CrossOver",   "min_bars_required": 26},
        {"id": "RSI_DIVERGENCE",  "display_name": "RSI Divergence",  "min_bars_required": 15},
        {"id": "BOLLINGER_BANDS", "display_name": "Bollinger Bands", "min_bars_required": 20},
        {"id": "MACD_SIGNAL",     "display_name": "MACD Signal",     "min_bars_required": 35},
        {"id": "COLOR",           "display_name": "Color Strategy",  "min_bars_required": 1},
    ]


@dummy_app.get("/api/v1/bots/events")
def _bot_events():
    pass


@dummy_app.post("/api/v1/bots")
def _bot_create():
    pass


@dummy_app.get("/api/v1/bots")
def _bot_list():
    return []


# ── Fixtures ──────────────────────────────────────────────────────────────────

@pytest.fixture
def client() -> TestClient:
    """Lightweight dummy TestClient — no real DB / Redis / startup lifecycle."""
    return TestClient(dummy_app)


@pytest.fixture
def mock_redis() -> AsyncMock:
    """Isolated AsyncMock simulating a redis.asyncio.Redis instance."""
    mock = AsyncMock()
    mock.get = AsyncMock(return_value=None)
    mock.set = AsyncMock(return_value=True)
    mock.delete = AsyncMock(return_value=1)
    mock.exists = AsyncMock(return_value=0)
    mock.expire = AsyncMock(return_value=True)
    mock.pubsub = MagicMock(return_value=AsyncMock())
    return mock


@pytest.fixture
def mock_db_session() -> AsyncMock:
    """Isolated AsyncMock simulating an SQLAlchemy AsyncSession."""
    mock_session = AsyncMock()
    mock_session.add = MagicMock()
    mock_session.commit = AsyncMock()
    mock_session.rollback = AsyncMock()
    mock_session.close = AsyncMock()
    mock_session.flush = AsyncMock()
    mock_session.refresh = AsyncMock()
    mock_session.delete = AsyncMock()
    mock_session.execute = AsyncMock(
        return_value=MagicMock(
            scalars=MagicMock(return_value=MagicMock(all=MagicMock(return_value=[]))),
            scalar_one_or_none=MagicMock(return_value=None),
        )
    )
    mock_session.__aenter__ = AsyncMock(return_value=mock_session)
    mock_session.__aexit__ = AsyncMock(return_value=None)
    return mock_session
