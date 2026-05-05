# settings.js

## ELI5 Summary
This file acts as the postman for the Settings page. Whenever you change your name, update a notification preference, or delete your account, this file ensures that information is safely delivered to the server. If the internet hiccups for a second, it will automatically try sending the message again.

## Industry-Level Documentation

### 1. Overview
`settings.js` handles the broad array of API calls required by the `SettingsPage`. It intentionally bypasses React Query, relying instead on raw Axios promises wrapped in a custom retry utility. This design choice aligns with the typical usage pattern of a settings page: infrequent, explicit reads and writes rather than continuous data synchronization.

### 2. Nomenclature & Structure
- **Resilient Reads**: Introduces a custom `withRetry` higher-order function to automatically retry GET requests on transient network failures, improving UX on spotty connections.

### 3. Dependencies & Imports
- **Axios Instance**: `api` imported from `../lib/axiosClient`.

### 4. Key Components / Functions / Classes

#### `withRetry(fn, retries = 2, delayMs = 250)`
- **Purpose**: A wrapper function that attempts to execute an async function. If it fails *and* the failure appears to be a transient network error (e.g., no HTTP response received), it waits `delayMs` multiplied by the attempt number, then tries again.

#### Profile & Preferences Endpoints
- `getProfile` / `updateProfile`: Manages basic user metadata.
- `getNotificationPreferences` / `updateNotificationPreferences`: Manages alerting toggles.
- `getTradingPreferences` / `updateTradingPreferences`: Manages default values for bot creation.

#### Security & Session Endpoints
- `getActiveSessions` / `revokeAllSessions`: Device management.
- `setupTwoFA` / `verifyTwoFA`: Authenticator app integration flow.
- `exportUserData` / `deleteUserAccount`: GDPR/CCPA compliance features.

#### Exchange Integration
- `getBinanceSettings` / `saveBinanceSettings`: Secure management of third-party API keys.

### 5. Execution Flow / Logic
1. When `SettingsPage` mounts, it calls `getProfile()`.
2. `getProfile` invokes `withRetry(() => api.get('/users/profile'))`.
3. If the request succeeds, it returns immediately.
4. If the user's connection drops entirely before the server responds, `withRetry` catches the error. Seeing no `.response` object attached to the Axios error, it waits 250ms and tries again.
5. If it fails 3 times total, the error bubbles up to the component, where it is caught and displayed via a toast notification.
