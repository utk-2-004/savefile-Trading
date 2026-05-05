# users.py

## ELI5 Summary
This is the user account manager. It handles updating your profile details, saving your notification preferences, storing your avatar, and dealing with Two-Factor Authentication (sending the email with the 6-digit code).

## Industry-Level Documentation

### 1. Overview
`app/api/v1/routes/users.py` handles User Profile metadata, Notification/Trading preferences, and Security/Session workflows. It acts as an abstraction layer over the `UserModel` and `UserSettingsModel`.

### 2. Nomenclature & Structure
- **Auto-vivification**: Because Auth is handled primarily by Supabase (Module 1), if a user authenticates successfully but doesn't exist in the local PostgreSQL database yet, the `PUT` routes automatically instantiate the user row.

### 3. Dependencies & Imports
- **Database**: `UserModel`, `UserSettingsModel`, `ApiKeyModel`.
- **Notification**: `send_trade_email` for 2FA OTP delivery.
- **Security**: `encrypt_api_key`, `decrypt_api_key`.

### 4. Key Components / Functions / Classes

#### Profile Endpoints
- `GET /profile`, `PUT /profile`, `POST /profile/avatar`: Manage standard user metadata.

#### Preference Endpoints
- `GET/PUT /preferences/notifications`: Manages the JSON blob storing toggles for email alerts, circuit breaker warnings, etc.
- `GET/PUT /preferences/trading`: Manages the JSON blob storing default bot parameters.

#### Security & 2FA Endpoints
- `POST /security/2fa/login-check`: An interstitial auth step. Checks if the user has `two_factor_enabled` in their preferences. If true, it generates a 6-digit OTP, stores it in an in-memory dictionary `_OTP_STORE`, and emails it via `send_trade_email`.
- `POST /security/2fa/verify`: Validates the user's input against the `_OTP_STORE`. Note: This in-memory store is ephemeral and will not persist across Uvicorn worker restarts; a production setup would migrate this to Redis.

#### GDPR Compliance
- `GET /export-data`: Stub endpoint for CCPA/GDPR data exports.
- `DELETE /account`: Purges the user's `UserModel` row from the database (cascading deletes handle related records depending on schema configuration).

### 5. Execution Flow / Logic (2FA OTP)
1. User logs in. Frontend calls `POST /security/2fa/login-check`.
2. Router queries the DB for the user's `notification_preferences`.
3. Sees `"two_factor_enabled": true`.
4. Generates `842911`. Saves `_OTP_STORE['user@email.com'] = '842911'`.
5. Calls SMTP mailer to send the code.
6. Returns `{"requires_2fa": True}` to frontend.
7. Frontend shows input box. User types code.
8. Frontend calls `POST /security/2fa/verify`. Router checks `_OTP_STORE`.
9. Returns success, user is admitted.
