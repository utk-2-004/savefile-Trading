# auth.py

## ELI5 Summary
This is the bouncer at the club door. When the frontend tries to get sensitive data, it shows a VIP pass (a "JWT" token). This file looks at that pass, checks with Supabase (the VIP list manager) to make sure it's not fake or expired, and if it's good, lets the user inside and announces their User ID to the rest of the app.

## Industry-Level Documentation

### 1. Overview
`app/core/auth.py` provides the FastAPI dependency responsible for protecting authenticated routes. It intercepts HTTP requests, extracts the Bearer token, and cryptographically verifies it against Supabase's signing mechanisms before injecting the `user_id` into the route handler.

### 2. Nomenclature & Structure
- **Dependency Injection**: Exposes `get_current_user`, designed to be used via FastAPI's `Depends()`.
- **Dual Verification Path**: Supports modern JWKS (asymmetric ES256/RS256 keys) and falls back to a shared secret (HS256) for legacy setups.

### 3. Dependencies & Imports
- **PyJWT**: For token decoding and JWKS client (`jwt.PyJWKClient`).
- **FastAPI**: `HTTPBearer`, `HTTPException`, `status`, `Depends`.
- **Config**: Relies heavily on `SUPABASE_URL` and `SUPABASE_JWT_SECRET` from `app.core.config`.

### 4. Key Components / Functions / Classes

#### `_get_jwks_client()`
- **Purpose**: A globally cached function (via `lru_cache`) that instantiates the PyJWKClient pointing to the Supabase `.well-known/jwks.json` endpoint.

#### `decode_token(token: str) -> str`
- **Purpose**: The core validation engine.
- **Logic**:
  1. Attempts to fetch the signing key from the JWKS client.
  2. Decodes the token. If the signature is valid, it extracts the `sub` (subject) claim.
  3. If JWKS fails or is unconfigured, it falls back to decoding with `SUPABASE_JWT_SECRET`.
  4. Raises an `HTTP 401 Unauthorized` if expired, malformed, or missing the `sub` claim.
- **Note**: This function is called directly by Server-Sent Event (SSE) endpoints where headers aren't easily passed, necessitating the token be pulled from query parameters.

#### `get_current_user(credentials) -> str`
- **Purpose**: The FastAPI dependency. Extracts the string token from the `HTTPAuthorizationCredentials` object and passes it to `decode_token`.

### 5. Execution Flow / Logic
1. A protected route is defined: `@router.get("/profile") async def get_profile(user_id: str = Depends(get_current_user)):`
2. An incoming HTTP request arrives with `Authorization: Bearer <token>`.
3. FastAPI's `HTTPBearer` extracts the token.
4. `get_current_user` calls `decode_token`.
5. `decode_token` verifies the token cryptographically.
6. If valid, the string UUID is returned and passed into the route handler as `user_id`.
7. If invalid, a 401 response is returned to the client immediately, terminating the request.
