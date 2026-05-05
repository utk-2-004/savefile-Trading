# exchange.py

## ELI5 Summary
This is a small helper file that takes your encrypted Binance API keys, decrypts them securely, and gives the rest of the application a ready-to-use "remote control" (a CCXT client) to talk to Binance.

## Industry-Level Documentation

### 1. Overview
`app/services/live/exchange.py` acts as a factory for instantiating asynchronous `ccxt.binance` exchange clients. It encapsulates the decryption of stored API credentials and the configuration of Binance-specific parameters (like `adjustForTimeDifference`).

### 2. Nomenclature & Structure
- **CCXT**: An open-source cryptocurrency trading library providing a unified API across hundreds of exchanges.
- **Sandbox Mode**: A boolean toggle determining whether to route API calls to the Binance Mainnet or the Binance Testnet (`testnet.binance.vision`).

### 3. Dependencies & Imports
- **ccxt**: `ccxt.async_support.binance`.
- **Security**: `decrypt_api_key` from `app.core.security`.

### 4. Key Components / Functions / Classes

#### `get_binance_client(...)`
- **Purpose**: Creates and configures a `ccxt.binance` instance.
- **Arguments**:
  - `api_key` / `secret`: The credentials to use.
  - `sandbox` (bool): If `True`, points to the Binance Testnet.
  - `encrypted` (bool): Defaults to `True`. Instructs the function to pass the keys through the Fernet symmetric decrypter before feeding them to CCXT.
- **Configuration**:
  - Enforces `enableRateLimit=True` to adhere to Binance's REST quotas.
  - Enforces `defaultType="spot"`.
  - Enables `adjustForTimeDifference=True` to prevent `Timestamp for this request is outside of the recvWindow` errors common in server environments with slight NTP clock drift.

### 5. Execution Flow / Logic
1. Route handler retrieves a user's `UserSettingsModel` row containing encrypted keys.
2. Calls `exchange = get_binance_client(settings.api_key, settings.secret, sandbox=False)`.
3. `get_binance_client` decrypts both strings in memory.
4. Initializes the `ccxt.async_support.binance` object with the plaintext keys.
5. Returns the instantiated client back to the caller for balance checking or order execution.
