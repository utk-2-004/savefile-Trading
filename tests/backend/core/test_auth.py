import pytest
from datetime import timedelta
import sys
import os

# Ensure backend app is importable
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "..", "backend"))

from app.core import auth

def test_decode_token_invalid():
    """Test that an invalid token raises an HTTPException."""
    with pytest.raises(Exception):
        auth.decode_token("invalid.token.here")

def test_get_jwks_client_caching():
    """Test that the JWKS client is cached (lru_cache)."""
    from app.core.auth import _get_jwks_client
    client1 = _get_jwks_client()
    client2 = _get_jwks_client()
    assert client1 is client2
