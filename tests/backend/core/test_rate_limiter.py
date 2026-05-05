import pytest
from fastapi import Request
import sys
import os

# Ensure backend app is importable
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "..", "backend"))

from app.core.rate_limiter import limiter

def test_limiter_instantiation():
    """Test that the Limiter is correctly instantiated."""
    assert limiter is not None

def test_limiter_key_func():
    """Test that the default key function returns a remote address."""
    scope = {"type": "http", "client": ("127.0.0.1", 8000)}
    request = Request(scope)
    key = limiter.key_func(request)
    assert key == "127.0.0.1"
