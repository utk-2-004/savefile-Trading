import pytest
from unittest.mock import AsyncMock, patch
import sys
import os
import uuid

# Ensure backend app is importable
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "backend"))

from app.api.v1.routes import bots

@pytest.mark.asyncio
async def test_bot_normalization():
    """Test the _to_response internal helper for bot status normalization."""
    mock_bot = MagicMock()
    mock_bot.id = "bot-1"
    mock_bot.name = "Test Bot"
    mock_bot.symbol = "BTCUSDT"
    mock_bot.environment = "TESTNET"
    mock_bot.status = "PAUSED_LIMIT_REACHED"
    mock_bot.parameters = {}
    mock_bot.daily_pnl_upper_limit = 100
    mock_bot.daily_pnl_lower_limit = -100
    mock_bot.created_at = None
    mock_bot.requires_permission = False
    mock_bot.state = None
    
    resp = bots._to_response(mock_bot)
    assert resp.status == "PAUSED"
