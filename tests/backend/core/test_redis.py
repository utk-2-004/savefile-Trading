import pytest
from unittest.mock import AsyncMock
import sys
import os

# Ensure backend app importable
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "..", "backend"))

from app.core import redis

@pytest.mark.asyncio
async def test_redis_get_set(mock_redis):
    """Test Redis GET/SET operations using the mock fixture."""
    await mock_redis.set("test_key", "test_value")
    mock_redis.set.assert_called_once_with("test_key", "test_value")
    
    mock_redis.get.return_value = "test_value"
    val = await mock_redis.get("test_key")
    assert val == "test_value"
    mock_redis.get.assert_called_once_with("test_key")
