import pytest
import sys
import os

# Ensure backend app is importable
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "..", "backend"))

from app.core.config import settings

def test_settings_initialization():
    """Test that core configuration settings load base variables."""
    assert settings.APP_NAME == "Algo Kaisen"
    assert settings.API_V1_STR == "/api/v1"

def test_binance_history_base_url():
    """Test the resolution of Binance history base URL based on testnet setting."""
    if settings.BINANCE_USE_TESTNET_FOR_HISTORY:
        assert settings.binance_history_base_url == settings.BINANCE_TESTNET_BASE_URL
    else:
        assert settings.binance_history_base_url == settings.BINANCE_MAINNET_BASE_URL
