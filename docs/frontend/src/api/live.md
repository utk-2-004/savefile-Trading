# live.js

## ELI5 Summary
This is the most complex communication file. It handles real-time connections to the live market. Instead of just sending a request and waiting for a response, it opens continuous "radio channels" (WebSockets) to listen for constantly updating prices and instant alerts about your live trades.

## Industry-Level Documentation

### 1. Overview
`live.js` provides both standard REST helper functions and robust, resilient WebSocket factories designed specifically for the `LiveTradingPage`. It bypasses React Query for high-frequency data, opting for raw HTTP promises and native `WebSocket` instances to ensure maximum performance and minimize React render cycles.

### 2. Nomenclature & Structure
- **Resilient WebSockets**: Implements an internal `_createResilientWs` factory that utilizes an exponential back-off algorithm to automatically reconnect dropped connections.
- **Direct Binance Fetching**: `fetchOhlcv` circumvents the Python backend entirely, fetching initial chart data directly from Binance to reduce server load.

### 3. Dependencies & Imports
- **Axios Instance**: `api` imported from `../lib/axiosClient`.

### 4. Key Components / Functions / Classes

#### REST Helpers (`getWalletBalances`, `getPositions`, etc.)
- **Purpose**: Standard async functions wrapping Axios calls. They do not use React Query, allowing the `LiveTradingPage` to tightly control exactly *when* synchronization occurs (e.g., manually triggering a re-sync after a WS reconnection).

#### `fetchOhlcv(symbol, interval, limit)`
- **Purpose**: Direct HTTP GET to `https://data-api.binance.vision`. Parses the raw nested arrays into a structured `{ time, open, high, low, close }` format required by Lightweight Charts.

#### `_createResilientWs(factory, handlers, onReconnect, mountedRef)`
- **Purpose**: Core reconnection logic.
- **Logic**: If the socket closes and `manualClose` is not flagged, it waits `backoff` milliseconds (starting at 1s, doubling up to 30s) and tries to reconnect.

#### `createPublicWs` / `createPrivateWs`
- **Purpose**: Public API exposing the resilient WS factory for specific backend endpoints. The private version injects the Supabase JWT token as a URI query parameter.

### 5. Execution Flow / Logic
1. `LiveTradingPage` calls `createPublicWs()`.
2. The factory opens the connection. If the user's internet drops, the `onclose` event fires.
3. The `reconnectTimer` starts (e.g., 1000ms).
4. After 1s, it attempts reconnection. If it fails, `onclose` fires again, and the timer doubles to 2000ms.
5. Once connection succeeds, `backoff` resets to 1000ms, and the `onReconnect` callback is fired, allowing the frontend to pull fresh REST data to cover the gap in time it was disconnected.
