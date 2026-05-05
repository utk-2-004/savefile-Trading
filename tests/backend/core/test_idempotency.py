import pytest
from fastapi import Request, HTTPException
import sys
import os

# Ensure backend app is importable
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "..", "backend"))

from app.core import idempotency

@pytest.mark.asyncio
async def test_idempotency_headers_missing():
    """Test that missing Idempotency-Key header allows pass-through with no-op context."""
    scope = {"type": "http", "headers": []}
    request = Request(scope)
    ctx = await idempotency.idempotency_dep(request, idempotency_key=None)
    assert ctx.key is None
    assert ctx.cached_response is None

@pytest.mark.asyncio
async def test_idempotency_invalid_uuid():
    """Test that an invalid UUID v4 raises a 400 error."""
    scope = {"type": "http", "headers": []}
    request = Request(scope)
    with pytest.raises(HTTPException) as exc:
        await idempotency.idempotency_dep(request, idempotency_key="not-a-uuid")
    assert exc.value.status_code == 400
