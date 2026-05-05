import pytest
import sys
import os
from datetime import date
from unittest.mock import AsyncMock, MagicMock

# Ensure backend app is importable
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "..", "backend"))

from app.services.market_data.binance import BinanceMarketData

@pytest.mark.asyncio
async def test_binance_validate_symbol_fail(mocker):
    """Test that validate_symbol returns False when Binance API returns 404."""
    mock_response = MagicMock()
    mock_response.status_code = 404
    mocker.patch("httpx.AsyncClient.get", return_value=mock_response)
    
    service = BinanceMarketData()
    is_valid = await service.validate_symbol("INVALID_SYMBOL")
    assert is_valid is False
