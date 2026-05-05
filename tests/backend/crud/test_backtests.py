import pytest
from unittest.mock import AsyncMock, MagicMock
import sys
import os

# Ensure backend app is importable
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "..", "backend"))

from app.crud import backtests
from app.schemas.backtest import BacktestRunRequest

@pytest.mark.asyncio
async def test_get_backtest_not_found(mock_db_session):
    """Test that get_backtest returns None if the ID is not found."""
    mock_db_session.execute.return_value = MagicMock(scalar_one_or_none=MagicMock(return_value=None))
    res = await backtests.get_backtest(mock_db_session, "missing-id")
    assert res is None

@pytest.mark.asyncio
async def test_list_all_backtests_empty(mock_db_session):
    """Test that list_all_backtests returns an empty list if no rows exist."""
    mock_db_session.execute.return_value = MagicMock(scalars=MagicMock(return_value=MagicMock(all=MagicMock(return_value=[]))))
    res = await backtests.list_all_backtests(mock_db_session)
    assert res == []
