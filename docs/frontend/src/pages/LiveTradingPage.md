# LiveTradingPage.jsx

## ELI5 Summary
This is the "pro" dashboard for real-money trading. It shows a live price chart that updates every second, a constantly moving order book, your current live cash balances, and lists of all the trades you are currently in or have recently completed. It also alerts you if one of your bots needs your permission to make a trade.

## Industry-Level Documentation

### 1. Overview
`LiveTradingPage.jsx` is an advanced, high-density interface for monitoring live market conditions and executing real-world portfolio management. It integrates dual WebSocket connections (one public for high-frequency market data, one private for account-specific events) alongside standard REST polling to maintain a synchronized state of the user's live Binance/exchange account.

### 2. Nomenclature & Structure
- **Dual WebSocket Architecture**: 
  - `publicWsRef`: Connects to public data streams (tickers, order books, klines).
  - `privateWsRef`: Authenticated stream listening for `BALANCE_UPDATED`, `ORDER_EXECUTED`, and `APPROVAL_REQUESTED` events from the backend.
- **Tabbed Sub-Views**: The lower half of the UI organizes `Positions`, `Orders`, and `History` into tabs to manage vertical space.

### 3. Dependencies & Imports
- **State/Hooks**: Heavy use of `useCallback`, `useMemo`, `useRef`, `useEffect`.
- **API**: Comprehensive import of live execution endpoints (`approveOrder`, `getOpenOrders`, `getPositions`, `getWalletBalances`, `panicClosePosition`, etc.).
- **Components**: `<LiveChart />` for rendering the high-frequency kline data.

### 4. Key Components / Functions / Classes

#### `LiveTradingPage`
- **Purpose**: Render the live trading terminal.
- **State Highlights**:
  - `symbol` (string): The currently active trading pair. Modifying this triggers a teardown and rebuild of the WebSocket connections.
  - `orderBook` (object): Maintains the top 15 bids and asks.
  - `approvalRequest` (object): Populated when the private WS receives an `APPROVAL_REQUESTED` event, triggering a UI banner.

#### `loadRestData()`
- **Purpose**: A heavy, aggregated `Promise.all` fetch that pulls wallet balances, open positions, orders, history, and active bots from the REST API. Used on initial mount, and as a fallback sync mechanism when the WS drops or processes a major mutation.

#### `handleApprove(orderId)`, `handleClosePosition(posId)`, `handleCancelOrder(orderId)`
- **Purpose**: Mutation handlers for interacting with live exchange objects. They trigger the API call, present a toast notification, and immediately invoke `loadRestData()` to sync the UI.

### 5. Execution Flow / Logic
1. **Mount**: `loadRestData()` fetches initial state. `loadOhlcv()` fetches the last 100 historical candles for the chart.
2. **WebSockets**: The `useEffect` block establishes both the Public and Private WS connections.
3. **High-Frequency Updates**: As `kline` events arrive via the public WS, they are parsed and pushed *imperatively* into the `<LiveChart />` via `chartRef.current?.updateCandle(ohlc)`, explicitly avoiding React state updates to maintain 60FPS rendering performance.
4. **Human-in-the-Loop**: If a bot is configured to require permission, the backend fires an `APPROVAL_REQUESTED` event over the private WS. The UI captures this, displays a high-visibility warning banner, and awaits the user's click on `handleApprove()`.
5. **URL Params**: An effect checks for `?approve_order=ID` in the URL (often clicked from email alerts) and automatically triggers the approval flow if present.
