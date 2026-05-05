"""
tests/backend/test_backtest.py
────────────────────────────────
Comprehensive test suite for the Backtesting Engine — Module 2 (Binance/Crypto).

Tests cover:
  - Schema validation (BacktestRunRequest, enums, field constraints)
  - Strategy classes (EMA Crossover, RSI Divergence, Bollinger Bands, MACD Signal)
  - Backtest engine (run_backtest, data pipeline, error handling)
  - API endpoints (/api/v1/backtest/run, /strategies, /health)

Run:
    cd backend
    pytest ../tests/backend/test_backtest.py -v
"""

from __future__ import annotations

import asyncio
import sys
import os
from datetime import date
from typing import Any, Dict
from unittest.mock import AsyncMock, MagicMock, patch

import numpy as np
import pandas as pd
import pytest

# Ensure backend app is importable from the tests directory
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "backend"))

from app.schemas.backtest import (
    BacktestRunRequest,
    BacktestStatus,
    OrderSizeMode,
    StrategyName,
    TradingMarket,
    ContractType,
    Interval,
    CandleSource,
    EMACrossoverParams,
    RSIDivergenceParams,
    BollingerBandsParams,
    MACDSignalParams,
    BacktestStatistics,
    BacktestParameters,
    BacktestRunResponse,
    EquityPoint,
    TradeRecord,
    BacktestListItem,
)
from app.modules.backtest.strategies import get_strategy_class, list_strategies, STRATEGY_REGISTRY
from app.modules.backtest.strategies.base import BaseStrategy, StrategyConfigError
from app.modules.backtest.engine import BacktestError, _bars_to_dataframe, get_chart_path
from app.services.market_data.base import OHLCV


# ─── Helpers ──────────────────────────────────────────────────────────────────

def _make_ohlcv_df(n: int = 120, start_price: float = 30_000.0) -> pd.DataFrame:
    """Create a backtesting.py-compatible DataFrame with OHLCV columns."""
    np.random.seed(42)
    prices = start_price + np.cumsum(np.random.randn(n) * 200)
    prices = prices.clip(min=1.0)
    index = pd.date_range("2024-01-01", periods=n, freq="D", tz="UTC")
    return pd.DataFrame(
        {
            "Open":   prices,
            "High":   prices * 1.005,
            "Low":    prices * 0.995,
            "Close":  prices + np.random.randn(n) * 50,
            "Volume": np.abs(np.random.randn(n)) * 1_000_000 + 100_000,
        },
        index=index,
    )


def _make_ohlcv_bars(n: int = 120) -> list:
    """Create a list of OHLCV dataclass instances (from the service layer)."""
    np.random.seed(0)
    prices = 30_000 + np.cumsum(np.random.randn(n) * 200)
    index = pd.date_range("2024-01-01", periods=n, freq="D", tz="UTC")
    return [
        OHLCV(
            timestamp=str(ts),
            open=float(p),
            high=float(p * 1.005),
            low=float(p * 0.995),
            close=float(p + 10),
            volume=500_000.0,
        )
        for ts, p in zip(index, prices)
    ]


def _make_request(**overrides) -> BacktestRunRequest:
    defaults: Dict[str, Any] = {
        "strategy":        StrategyName.EMA_CROSSOVER,
        "strategy_config": {"fast_period": 5, "slow_period": 10, "source": "CLOSE"},
        "name":            "Test Backtest Run",
        "symbol":          "BTCUSDT",
        "interval":        "1d",
        "trading_market":  "BINANCE",
        "initial_cash":    10_000.0,
        "commission":      0.001,
        "slippage":        0.0005,
        "order_size_mode": OrderSizeMode.PCT_EQUITY,
        "order_size_pct":  100.0,
        "intraday":        False,
        "start_date":      date(2024, 1, 1),
        "end_date":        date(2024, 6, 30),
    }
    defaults.update(overrides)
    return BacktestRunRequest(**defaults)


# ─── Schema Tests ──────────────────────────────────────────────────────────────

class TestBacktestSchemas:
    """Validate BacktestRunRequest and related Pydantic models."""

    def test_valid_request_creates_correctly(self):
        """Base case: A fully valid request should parse without error."""
        req = _make_request()
        assert req.symbol == "BTCUSDT"
        assert req.trading_market == TradingMarket.BINANCE
        assert req.order_size_mode == OrderSizeMode.PCT_EQUITY
        assert req.initial_cash == 10_000.0

    def test_symbol_is_uppercased_automatically(self):
        """Validator: symbol field auto-uppercases via @field_validator."""
        req = _make_request(symbol="btcusdt")
        assert req.symbol == "BTCUSDT"

    def test_mixed_case_symbol_is_uppercased(self):
        req = _make_request(symbol="ethUsdt")
        assert req.symbol == "ETHUSDT"

    def test_start_date_before_end_date_raises(self):
        """Edge case: start_date >= end_date must raise ValidationError."""
        from pydantic import ValidationError
        with pytest.raises(ValidationError):
            _make_request(start_date=date(2024, 6, 30), end_date=date(2024, 1, 1))

    def test_equal_dates_raise_validation_error(self):
        from pydantic import ValidationError
        with pytest.raises(ValidationError):
            _make_request(start_date=date(2024, 3, 1), end_date=date(2024, 3, 1))

    def test_fixed_usdt_mode_requires_amount(self):
        """Edge case: FIXED_USDT mode without order_size_usdt must fail."""
        from pydantic import ValidationError
        with pytest.raises(ValidationError):
            _make_request(
                order_size_mode=OrderSizeMode.FIXED_USDT,
                order_size_usdt=None,
            )

    def test_fixed_usdt_mode_with_amount_passes(self):
        req = _make_request(
            order_size_mode=OrderSizeMode.FIXED_USDT,
            order_size_usdt=500.0,
        )
        assert req.order_size_usdt == 500.0

    def test_unsupported_trading_market_raises(self):
        """Edge case: Only BINANCE is a valid TradingMarket per SRS §1.2."""
        from pydantic import ValidationError
        with pytest.raises(ValidationError):
            _make_request(trading_market="NSE")

    def test_negative_initial_cash_raises(self):
        from pydantic import ValidationError
        with pytest.raises(ValidationError):
            _make_request(initial_cash=-100.0)

    def test_commission_out_of_range_raises(self):
        from pydantic import ValidationError
        with pytest.raises(ValidationError):
            _make_request(commission=0.5)   # max is 0.1

    def test_strategy_name_enum_values(self):
        """All StrategyName enum members must be present."""
        ids = {s.value for s in StrategyName}
        for expected in ("EMA_CROSSOVER", "RSI_DIVERGENCE", "BOLLINGER_BANDS", "MACD_SIGNAL", "COLOR"):
            assert expected in ids

    def test_interval_enum_has_1d(self):
        assert Interval.D1.value == "1d"

    def test_order_size_pct_bounds(self):
        """order_size_pct must be between 1 and 100."""
        from pydantic import ValidationError
        with pytest.raises(ValidationError):
            _make_request(order_size_pct=0.5)
        with pytest.raises(ValidationError):
            _make_request(order_size_pct=101.0)


class TestEMACrossoverParams:
    """Unit tests for EMACrossoverParams schema."""

    def test_valid_params(self):
        p = EMACrossoverParams(fast_period=12, slow_period=26)
        assert p.fast_period == 12
        assert p.slow_period == 26

    def test_fast_must_be_less_than_slow(self):
        from pydantic import ValidationError
        with pytest.raises(ValidationError):
            EMACrossoverParams(fast_period=26, slow_period=12)

    def test_equal_periods_raises(self):
        from pydantic import ValidationError
        with pytest.raises(ValidationError):
            EMACrossoverParams(fast_period=20, slow_period=20)

    def test_default_source_is_close(self):
        p = EMACrossoverParams()
        assert p.source == CandleSource.CLOSE


class TestRSIDivergenceParams:
    """Unit tests for RSIDivergenceParams schema."""

    def test_valid_params(self):
        p = RSIDivergenceParams(period=14, overbought=70.0, oversold=30.0)
        assert p.period == 14

    def test_oversold_must_be_less_than_overbought(self):
        from pydantic import ValidationError
        with pytest.raises(ValidationError):
            RSIDivergenceParams(oversold=80.0, overbought=30.0)


class TestBollingerBandsParams:
    """Unit tests for BollingerBandsParams schema."""

    def test_valid_params(self):
        p = BollingerBandsParams(period=20, std_dev=2.0)
        assert p.period == 20
        assert p.std_dev == 2.0

    def test_period_minimum_is_2(self):
        from pydantic import ValidationError
        with pytest.raises(ValidationError):
            BollingerBandsParams(period=1)


class TestMACDSignalParams:
    """Unit tests for MACDSignalParams schema."""

    def test_valid_params(self):
        p = MACDSignalParams(fast_period=12, slow_period=26, signal_period=9)
        assert p.signal_period == 9

    def test_fast_must_be_less_than_slow(self):
        from pydantic import ValidationError
        with pytest.raises(ValidationError):
            MACDSignalParams(fast_period=30, slow_period=12, signal_period=9)


# ─── Strategy Registry Tests ───────────────────────────────────────────────────

class TestStrategyRegistry:
    """Unit tests for the strategy registry module."""

    def test_all_expected_strategies_registered(self):
        for sid in ("EMA_CROSSOVER", "RSI_DIVERGENCE", "BOLLINGER_BANDS", "MACD_SIGNAL", "COLOR"):
            cls = get_strategy_class(sid)
            assert cls is not None

    def test_unknown_strategy_raises_key_error(self):
        with pytest.raises(KeyError):
            get_strategy_class("UNKNOWN_STRATEGY_XYZ")

    def test_case_insensitive_lookup(self):
        """get_strategy_class should accept lowercase names."""
        cls = get_strategy_class("ema_crossover")
        assert cls is not None

    def test_list_strategies_returns_metadata(self):
        strategies = list_strategies()
        assert isinstance(strategies, list)
        assert len(strategies) >= 4
        ids = [s["id"] for s in strategies]
        assert "EMA_CROSSOVER" in ids
        assert "RSI_DIVERGENCE" in ids

    def test_list_strategies_has_required_keys(self):
        for entry in list_strategies():
            assert "id" in entry
            assert "display_name" in entry
            assert "min_bars_required" in entry


# ─── Strategy Class Tests (backtesting.py integration) ────────────────────────

class TestEMACrossoverStrategy:
    """Tests for EMACrossoverStrategy class behaviour."""

    def test_strategy_has_display_name(self):
        cls = get_strategy_class("EMA_CROSSOVER")
        assert cls.display_name == "EMA CrossOver"

    def test_min_bars_required_matches_slow_period(self):
        cls = get_strategy_class("EMA_CROSSOVER")
        # Default slow_period is 26
        assert cls.get_min_bars_required() == cls.slow_period

    def test_strategy_id_correct(self):
        cls = get_strategy_class("EMA_CROSSOVER")
        assert cls.strategy_id == "EMA_CROSSOVER"


class TestRSIDivergenceStrategy:
    """Tests for RSIDivergenceStrategy class behaviour."""

    def test_strategy_has_correct_display_name(self):
        cls = get_strategy_class("RSI_DIVERGENCE")
        assert cls.display_name == "RSI Divergence"

    def test_min_bars_required_is_period_plus_one(self):
        cls = get_strategy_class("RSI_DIVERGENCE")
        assert cls.get_min_bars_required() == cls.period + 1

    def test_default_overbought_level(self):
        cls = get_strategy_class("RSI_DIVERGENCE")
        assert cls.overbought == 70.0

    def test_default_oversold_level(self):
        cls = get_strategy_class("RSI_DIVERGENCE")
        assert cls.oversold == 30.0


class TestBollingerBandsStrategy:
    """Tests for BollingerBandsStrategy class behaviour."""

    def test_display_name(self):
        cls = get_strategy_class("BOLLINGER_BANDS")
        assert cls.display_name == "Bollinger Bands"

    def test_min_bars_equals_period(self):
        cls = get_strategy_class("BOLLINGER_BANDS")
        assert cls.get_min_bars_required() == cls.period

    def test_default_std_dev(self):
        cls = get_strategy_class("BOLLINGER_BANDS")
        assert cls.std_dev == 2.0


class TestMACDSignalStrategy:
    """Tests for MACDSignalStrategy class behaviour."""

    def test_display_name(self):
        cls = get_strategy_class("MACD_SIGNAL")
        assert cls.display_name == "MACD Signal"

    def test_min_bars_is_slow_plus_signal(self):
        cls = get_strategy_class("MACD_SIGNAL")
        expected = cls.slow_period + cls.signal_period
        assert cls.get_min_bars_required() == expected


# ─── Engine Helper Tests ───────────────────────────────────────────────────────

class TestEngineHelpers:
    """Tests for pure helper functions in the engine module."""

    def test_bars_to_dataframe_returns_correct_columns(self):
        bars = _make_ohlcv_bars(50)
        df = _bars_to_dataframe(bars)
        for col in ("Open", "High", "Low", "Close", "Volume"):
            assert col in df.columns

    def test_bars_to_dataframe_index_is_datetime(self):
        bars = _make_ohlcv_bars(50)
        df = _bars_to_dataframe(bars)
        assert pd.api.types.is_datetime64_any_dtype(df.index)

    def test_bars_to_dataframe_sorted_ascending(self):
        bars = _make_ohlcv_bars(50)
        df = _bars_to_dataframe(bars)
        assert df.index.is_monotonic_increasing

    def test_bars_to_dataframe_drops_nan_rows(self):
        """Rows with NaN OHLC values should be dropped."""
        bars = _make_ohlcv_bars(20)
        # Inject a bad bar
        bars[5] = OHLCV(
            timestamp=bars[5].timestamp,
            open=float("nan"),
            high=float("nan"),
            low=float("nan"),
            close=float("nan"),
            volume=0.0,
        )
        df = _bars_to_dataframe(bars)
        assert df.shape[0] == 19   # one row should be dropped

    def test_get_chart_path_returns_none_for_missing_id(self):
        path = get_chart_path("nonexistent-backtest-id-xyz-000")
        assert path is None


# ─── Engine Integration Tests (mocked market data) ────────────────────────────

class TestBacktestEngine:
    """Integration tests for run_backtest() with mocked I/O."""

    def test_run_backtest_raises_on_no_data(self):
        req = _make_request()
        with patch(
            "app.modules.backtest.engine.get_historical_data",
            new_callable=AsyncMock,
        ) as mock_fetch, patch(
            "app.modules.backtest.engine._persist_result_stub",
            new_callable=AsyncMock,
        ):
            mock_fetch.return_value = []
            with pytest.raises(BacktestError, match="No data returned"):
                asyncio.get_event_loop().run_until_complete(
                    __import__(
                        "app.modules.backtest.engine", fromlist=["run_backtest"]
                    ).run_backtest(req)
                )

    def test_run_backtest_raises_on_insufficient_bars(self):
        """Too few bars for the strategy's min_bars_required → BacktestError."""
        req = _make_request(
            strategy=StrategyName.EMA_CROSSOVER,
            strategy_config={"fast_period": 50, "slow_period": 200},
        )
        bars = _make_ohlcv_bars(5)   # far below 200
        with patch(
            "app.modules.backtest.engine.get_historical_data",
            new_callable=AsyncMock,
        ) as mock_fetch, patch(
            "app.modules.backtest.engine._persist_result_stub",
            new_callable=AsyncMock,
        ):
            mock_fetch.return_value = bars
            with pytest.raises(BacktestError, match="Insufficient data"):
                asyncio.get_event_loop().run_until_complete(
                    __import__(
                        "app.modules.backtest.engine", fromlist=["run_backtest"]
                    ).run_backtest(req)
                )


# ─── API Endpoint Tests (real app) ────────────────────────────────────────────

class TestBacktestAPIEndpoints:
    """Tests against the full FastAPI app (integration level)."""

    def _get_client(self):
        from fastapi.testclient import TestClient
        from app.main import app
        return TestClient(app)

    def test_global_health_endpoint(self):
        c = self._get_client()
        resp = c.get("/health")
        assert resp.status_code == 200
        assert resp.json()["status"] == "ok"

    def test_backtest_health_endpoint(self):
        c = self._get_client()
        resp = c.get("/api/v1/backtest/health")
        assert resp.status_code == 200
        data = resp.json()
        assert data["status"] == "ok"
        assert "cache" in data

    def test_strategies_endpoint_returns_list(self):
        c = self._get_client()
        resp = c.get("/api/v1/backtest/strategies")
        assert resp.status_code == 200
        strategies = resp.json()
        assert isinstance(strategies, list)
        ids = [s["id"] for s in strategies]
        for sid in ("EMA_CROSSOVER", "RSI_DIVERGENCE", "BOLLINGER_BANDS", "MACD_SIGNAL"):
            assert sid in ids

    def test_strategies_have_required_fields(self):
        c = self._get_client()
        resp = c.get("/api/v1/backtest/strategies")
        for s in resp.json():
            assert "id" in s
            assert "display_name" in s
            assert "min_bars_required" in s

    def test_backtest_run_empty_body_returns_422(self):
        c = self._get_client()
        resp = c.post("/api/v1/backtest/run", json={})
        assert resp.status_code in (401, 422)  # 401 if auth required, 422 if validation

    def test_backtest_run_invalid_dates_returns_422(self):
        c = self._get_client()
        payload = {
            "strategy": "EMA_CROSSOVER",
            "strategy_config": {"fast_period": 5, "slow_period": 10},
            "name": "Bad Dates Test",
            "symbol": "BTCUSDT",
            "interval": "1d",
            "trading_market": "BINANCE",
            "initial_cash": 10000,
            "commission": 0.001,
            "slippage": 0.0005,
            "order_size_mode": "PCT_EQUITY",
            "order_size_pct": 100.0,
            "intraday": False,
            "start_date": "2024-06-30",
            "end_date": "2024-01-01",
        }
        resp = c.post("/api/v1/backtest/run", json=payload)
        # Dates are invalid so should fail at Pydantic validation (422) or auth (401)
        assert resp.status_code in (401, 422)

    def test_backtest_run_invalid_market_rejected(self):
        c = self._get_client()
        payload = {
            "strategy": "EMA_CROSSOVER",
            "strategy_config": {},
            "name": "NSE Test",
            "symbol": "RELIANCE",
            "interval": "1d",
            "trading_market": "NSE",
            "initial_cash": 10000,
            "commission": 0.001,
            "slippage": 0.0005,
            "order_size_mode": "PCT_EQUITY",
            "order_size_pct": 100.0,
            "intraday": False,
            "start_date": "2024-01-01",
            "end_date": "2024-06-30",
        }
        resp = c.post("/api/v1/backtest/run", json=payload)
        assert resp.status_code in (401, 422)


# ─── Response Model Tests ──────────────────────────────────────────────────────

class TestResponseModels:
    """Validate Pydantic response model construction."""

    def test_equity_point_creation(self):
        pt = EquityPoint(timestamp="2024-01-01T00:00:00+00:00", value=10500.0)
        assert pt.value == 10500.0

    def test_trade_record_creation(self):
        tr = TradeRecord(
            trade_number=1,
            direction="LONG",
            entry_date="2024-01-05",
            entry_price=30000.0,
            exit_date="2024-01-10",
            exit_price=31000.0,
            quantity_usdt=10000.0,
            pnl=1000.0,
            return_pct=10.0,
            status="CLOSED",
        )
        assert tr.pnl == 1000.0
        assert tr.direction == "LONG"

    def test_backtest_statistics_fields(self):
        stats = BacktestStatistics(
            total_return=500.0,
            total_return_pct=5.0,
            final_portfolio_value=10500.0,
            win_rate=60.0,
            max_drawdown=-200.0,
            max_drawdown_pct=-2.0,
            total_trades=10,
            winning_trades=6,
            losing_trades=4,
            open_trades=0,
            avg_win=150.0,
            avg_loss=-75.0,
            profit_factor=2.0,
            avg_trade_duration_bars=3,
        )
        assert stats.win_rate == 60.0
        assert stats.total_trades == 10

    def test_backtest_list_item(self):
        from datetime import datetime
        item = BacktestListItem(
            backtest_id="abc-123",
            name="My Test",
            status=BacktestStatus.COMPLETED,
            strategy="EMA_CROSSOVER",
            symbol="BTCUSDT",
            total_return_pct=5.5,
            created_at=datetime.now(),
        )
        assert item.status == BacktestStatus.COMPLETED


# ─── OHLCV Dataclass Tests ────────────────────────────────────────────────────

class TestOHLCV:
    """Unit tests for the OHLCV dataclass from the services layer."""

    def test_ohlcv_field_types(self):
        bar = OHLCV(
            timestamp="2024-01-01T00:00:00+00:00",
            open=30000.0,
            high=30500.0,
            low=29500.0,
            close=30200.0,
            volume=500000.0,
        )
        assert isinstance(bar.open, float)
        assert isinstance(bar.close, float)
        assert isinstance(bar.timestamp, str)

    def test_ohlcv_high_gte_low(self):
        bar = OHLCV(
            timestamp="2024-01-01T00:00:00+00:00",
            open=30000.0,
            high=30500.0,
            low=29500.0,
            close=30200.0,
            volume=500000.0,
        )
        assert bar.high >= bar.low

    def test_bars_list_length(self):
        bars = _make_ohlcv_bars(50)
        assert len(bars) == 50
