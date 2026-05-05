# PaperTradingPage.jsx

## ELI5 Summary
This is your practice sandbox. It looks and feels exactly like the live trading page, but it uses "fake" money. You can launch bots here, watch them trade based on live market prices, and see if your strategies actually make a profit without risking any real cash.

## Industry-Level Documentation

### 1. Overview
`PaperTradingPage.jsx` provides a risk-free environment for forward-testing algorithmic strategies. It mirrors the UI paradigms of the live dashboard but interfaces exclusively with the application's paper-trading ledger and Binance Testnet connections. It integrates real-time Binance WebSockets directly from the client for chart rendering, bypassing the backend to reduce server load for simulated environments.

### 2. Nomenclature & Structure
- **Paper/Simulated**: Explicit terminology used throughout the UI to ensure the user never confuses this interface with live capital execution.
- **Direct Exchange WS**: Unlike `LiveTradingPage`, which routes public WS data through the Python backend, this component connects *directly* to `wss://stream.binance.com:9443` for kline data.

### 3. Dependencies & Imports
- **Charts**: `recharts` for the simulated equity curve, and the imperative `<LiveChart />` for the candlestick view.
- **API**: `usePaperBots`, `usePaperLedger`, `usePaperPortfolio` for reading simulation state. `useCreateBot`, `useUpdateBotState` for mutations.
- **Data**: Standard `axios` for fetching initial historical klines directly from Binance REST API.

### 4. Key Components / Functions / Classes

#### `PaperTradingPage`
- **Purpose**: Render the paper trading command center.
- **State**:
  - `assetMode` (string): Current selected pair.
  - `strategyId` (string), `allocation` (string), `botName` (string), `parameters` (object): Form state for deploying a new virtual bot.

#### `handleDeploy(e)`
- **Purpose**: Compiles the bot configuration form into a payload, forces `is_testnet: true`, and submits it to the backend via `useCreateBot()`.

### 5. Execution Flow / Logic
1. **Data Hydration**: React Query hooks fetch the simulated ledger, active testnet bots, and portfolio equity curve.
2. **Chart Synchronization**: 
   - Uses `axios` to fetch the last 100 1m candles directly from `api.binance.com`.
   - Opens a native `WebSocket` directly to Binance.
   - Pushes tick updates imperatively to the `LiveChart` via `chartRef.current.updateCandle()`.
3. **Form Dynamism**: As `strategyId` changes, an effect looks up the JSON schema for that strategy and resets the `parameters` state to the schema's default values, generating the dynamic input fields.
4. **SSE Integration**: Listens to the backend's `/bots/events` stream. If a `SUCCESS` event is broadcast (indicating a paper trade was filled), it calls `queryClient.invalidateQueries` to instantly refresh the ledger and portfolio graphs.
