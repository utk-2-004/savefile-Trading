import pytest
from unittest.mock import AsyncMock, MagicMock
import sys
import os

# Ensure backend app is importable
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "..", "backend"))

from app.crud import strategies

@pytest.mark.asyncio
async def test_get_strategy_by_type_code_none(mock_db_session):
    """Test that get_strategy_by_type_code returns None if type_code is missing."""
    mock_db_session.execute.return_value = MagicMock(scalar_one_or_none=MagicMock(return_value=None))
    res = await strategies.get_strategy_by_type_code(mock_db_session, "INVALID_TYPE")
    assert res is None

@pytest.mark.asyncio
async def test_list_strategies_call(mock_db_session):
    """Test that list_strategies calls the database execute method."""
    await strategies.list_strategies(mock_db_session)
    mock_db_session.execute.assert_called_once()
